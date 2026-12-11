"""Two actual ASGI processes share native PostgreSQL; no in-process broker substitute."""

import asyncio
import json
import os
import re
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from urllib.request import HTTPSHandler, ProxyHandler, Request, build_opener
from uuid import uuid4

import psycopg
import pytest
from autobahn.asyncio.websocket import WebSocketClientFactory, WebSocketClientProtocol
from channels.db import database_sync_to_async
from django.db import DatabaseError, connection
from django.test import Client
from django.utils import timezone

from apps.identity.models import Role, Staff
from apps.orders.models import DomainEvent, ProductionAssignment, RealtimeLease
from tests.realtime_proxy import (
    generate_certificate,
    restart_postgres_container,
    start_proxy,
    wait_for_port,
)
from tests.test_access import customer
from tests.test_identity import pin_client, post_with_csrf
from tests.test_orders import payload


class ProbeClient(WebSocketClientProtocol):
    def __init__(self):
        super().__init__()
        self.ready = asyncio.get_running_loop().create_future()
        self.messages = asyncio.Queue()

    def onOpen(self):
        self.ready.set_result(True)

    def onMessage(self, payload, isBinary):
        message = json.loads(payload)
        if message == {"type": "heartbeat"}:
            self.sendMessage(json.dumps({"type": "heartbeat_ack"}).encode())
            return
        self.messages.put_nowait(message)

    def onClose(self, wasClean, code, reason):
        self.close_code = code
        if not self.ready.done():
            self.ready.set_exception(RuntimeError("WebSocket handshake refused"))
        self.messages.put_nowait(None)


@pytest.mark.django_db(transaction=True)
def test_committed_order_notifies_two_independent_native_asgi_processes(
    point_data, catalog_data, identity_data
):
    own, waiter = customer(point_data[1]), pin_client()
    unit = identity_data[0]
    role = Role.objects.get(unit=unit, name="KITCHEN")
    cook = Staff.objects.create(
        unit=unit, role=role, name="Kitchen", login_code="cook", pin_hash=identity_data[2].pin_hash
    )
    cook.permissions.set(role.suggested_permissions.all())
    ProductionAssignment.objects.create(staff=cook, sector=catalog_data[2])
    kitchen = Client(enforce_csrf_checks=True)
    assert post_with_csrf(
        kitchen, "/api/v1/staff/login/",
        {"company": "company-a", "unit": "unit-a", "login_code": "cook", "pin": "123456"},
    ).status_code == 200
    processes = []
    logs = []
    ports = []
    publications = []
    deliveries = []
    live_subscriptions = []
    root = Path(__file__).resolve().parents[2]
    log_directory = root / ".local"
    log_directory.mkdir(exist_ok=True)
    container = os.environ.get("TAPSERVE_CI_POSTGRES_CONTAINER")
    if container is not None:
        assert sys.platform == "linux" and os.environ.get("GITHUB_ACTIONS") == "true"
        assert os.environ.get("GITHUB_REF") == "refs/heads/homologacao/grupo-1"
        assert re.fullmatch(r"[a-f0-9]{64}", container)
        assert connection.settings_dict["HOST"] == "127.0.0.1"
        assert connection.settings_dict["NAME"] == "tapserve_lab"
    with connection.cursor() as cursor:
        cursor.execute("SELECT current_schema(), 'tapserve_events_' || md5(current_schema())")
        schema, channel = cursor.fetchone()
    assert schema.startswith("tapserve_test_") and len(schema) == 46
    environment = {
        **os.environ,
        "DJANGO_SETTINGS_MODULE": "config.settings.test",
        "TAPSERVE_TEST_SCHEMA": schema,
        "TAPSERVE_REALTIME_DEBUG": "1",
    }
    options = {"creationflags": subprocess.CREATE_NO_WINDOW} if os.name == "nt" else {}
    proxy = directory = tls = None
    proxy_ports = {}
    browser_scheme, socket_scheme = "http", "ws"

    def start_worker(port):
        log = tempfile.TemporaryFile(mode="w+t", encoding="utf-8", dir=log_directory)
        logs.append(log)
        # Fixed local interpreter, module and arguments.
        endpoint = (
            ["-e", f"ssl:port={port}:interface=127.0.0.1:privateKey={key}:certKey={certificate}"]
            if tls else ["-b", "127.0.0.1", "-p", str(port)]
        )
        return subprocess.Popen(  # noqa: S603
            [
                sys.executable, "-m", "config.daphne", *endpoint, "-v", "0",
                "--websocket-max-message-size", "256", "--websocket-max-frame-size", "256",
                "config.asgi:application",
            ],
            cwd=root / "backend",
            env=environment,
            stdout=log,
            stderr=subprocess.STDOUT,
            **options,
        )

    def wait_worker(port, process):
        deadline = time.monotonic() + (60 if os.name == "nt" else 20)
        while time.monotonic() < deadline:
            assert process.poll() is None, "Native ASGI process exited during startup"
            with socket.socket() as probe:
                if probe.connect_ex(("127.0.0.1", port)) == 0:
                    return
            time.sleep(0.1)
        raise AssertionError("Native ASGI startup timed out")

    def stop_worker(process):
        if process.poll() is None:
            process.terminate()
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=5)

    def replace_stopped_worker(index):
        previous = processes[index]
        assert previous.poll() is not None
        current = start_worker(ports[index])
        processes[index] = current
        assert current.pid != previous.pid
        wait_worker(ports[index], current)
        print(f"Daphne restart port={ports[index]} old_launcher={previous.pid} new_launcher={current.pid}")

    @database_sync_to_async
    def listener_pids_on_event_database():
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT pid FROM pg_stat_activity WHERE datname = current_database() "
                "AND application_name = 'tapserve_realtime'"
            )
            return {pid for (pid,) in cursor.fetchall()}

    try:
        if container:
            directory = tempfile.TemporaryDirectory(dir=log_directory)
            certificate, key, tls = generate_certificate(Path(directory.name))
            browser_scheme, socket_scheme = "https", "wss"
            environment["TAPSERVE_TEST_REQUIRE_WSS"] = "1"
        for _ in range(2):
            with socket.socket() as probe:
                probe.bind(("127.0.0.1", 0))
                port = probe.getsockname()[1]
            ports.append(port)
            processes.append(start_worker(port))
        assert processes[0].pid != processes[1].pid
        for port, process in zip(ports, processes, strict=True):
            wait_worker(port, process)
            print(f"Daphne port={port} launcher={process.pid}")
        if tls:
            proxy, proxy_ports = start_proxy(Path(directory.name), certificate, key, ports)
            print(f"Nginx TLS loopback entry to Daphne ports: {proxy_ports}")

        csrf_by_browser = {
            browser: browser.get("/api/v1/csrf/").json()["csrf_token"]
            for browser in (own, kitchen)
        }
        body = payload(catalog_data)
        opener = build_opener(ProxyHandler({}), *([HTTPSHandler(context=tls)] if tls else []))

        def native_http(port, path, data=None, browser=own):
            cookie = "; ".join(f"{name}={value.value}" for name, value in browser.cookies.items())
            headers = {"Host": "testserver", "Cookie": cookie}
            if data is not None:
                headers.update({
                    "Content-Type": "application/json", "X-CSRFToken": csrf_by_browser[browser],
                    "Origin": f"{browser_scheme}://testserver",
                })
            request = Request(  # noqa: S310 - fixed HTTP(S) scheme and loopback destination.
                f"{browser_scheme}://127.0.0.1:{proxy_ports.get(port, port)}{path}",
                data=json.dumps(data).encode() if data is not None else None,
                headers=headers,
            )
            with opener.open(request, timeout=10) as response:
                return response.status, json.load(response)

        async def scenario():
            transports = []
            protocols = []

            async def open_socket(port, browser, path):
                entry = proxy_ports.get(port, port)
                cookie = "; ".join(
                    f"{name}={value.value}" for name, value in browser.cookies.items()
                )
                factory = WebSocketClientFactory(
                    f"{socket_scheme}://127.0.0.1:{entry}/ws/v1/{path}/",
                    origin=f"{browser_scheme}://testserver",
                    headers={"Cookie": cookie},
                )
                factory.protocol = ProbeClient
                transport, protocol = await asyncio.get_running_loop().create_connection(
                    factory, "127.0.0.1", entry, ssl=tls,
                )
                transports.append(transport)
                protocols.append(protocol)
                await asyncio.wait_for(protocol.ready, timeout=10)
                assert (await asyncio.wait_for(protocol.messages.get(), timeout=10))[
                    "kind"
                ] == "SNAPSHOT_REQUIRED"
                print(f"Native WebSocket snapshot port={port} role={path}")
                return protocol

            async def order_frames(connections):
                frames = await asyncio.gather(*(
                    asyncio.wait_for(protocol.messages.get(), timeout=10) for protocol in connections
                ), return_exceptions=True)
                return ["timeout" if isinstance(frame, TimeoutError) else frame for frame in frames]

            def committed_order(receipt):
                batch = receipt["batch"]
                event = DomainEvent.objects.filter(kind="ORDER_CREATED").latest("id")
                assert str(event.session_id) == batch["session_id"]
                return str(event.id)

            async def await_database_and_released_leases():
                deadline = asyncio.get_running_loop().time() + 40
                while asyncio.get_running_loop().time() < deadline:
                    try:
                        ready = await database_sync_to_async(
                            lambda: not RealtimeLease.objects.filter(expires_at__gt=timezone.now()).exists()
                        )()
                        if ready:
                            return
                    except (psycopg.Error, DatabaseError):
                        pass
                    await asyncio.sleep(0.25)
                raise AssertionError("Database unavailable or live WebSocket leases abandoned")

            try:
                if proxy:
                    for entry in proxy_ports.values():
                        await wait_for_port(entry)
                public = await open_socket(ports[0], own, "public")
                await open_socket(ports[1], waiter, "staff")
                await open_socket(ports[1], kitchen, "staff")
                live_subscriptions.append(await listener_pids_on_event_database())
                status, receipt = await asyncio.to_thread(
                    native_http, ports[0], "/api/v1/public/orders/", body,
                )
                assert status == 201
                first_event = await database_sync_to_async(committed_order)(receipt)
                publications.append((0, {0, 1}, first_event))
                first_frames = await order_frames(protocols)
                deliveries.append((first_event, first_frames, 3))
                print(f"Native first order event_id={first_event} frames={first_frames}")
                for protocol in protocols:
                    with pytest.raises(TimeoutError):
                        await asyncio.wait_for(protocol.messages.get(), timeout=0.25)
                await asyncio.to_thread(stop_worker, processes[0])
                assert await asyncio.wait_for(public.messages.get(), timeout=10) is None
                status, current = await asyncio.to_thread(
                    native_http, ports[1], "/api/v1/public/orders/",
                )
                assert status == 200 and current["results"][0]["id"] == receipt["batch"]["id"]
                assert await asyncio.to_thread(
                    native_http, ports[1], "/api/v1/public/orders/", body,
                ) == (201, receipt)
                assert await database_sync_to_async(DomainEvent.objects.filter(kind="ORDER_CREATED").count)() == 1

                status, receipt = await asyncio.to_thread(
                    native_http, ports[1], "/api/v1/public/orders/", payload(catalog_data),
                )
                assert status == 201
                second_event = await database_sync_to_async(committed_order)(receipt)
                publications.append((1, {1}, second_event))
                second_frames = await order_frames(protocols[1:])
                deliveries.append((second_event, second_frames, 2))
                print(f"Native order while A is stopped event_id={second_event} frames={second_frames}")

                await asyncio.to_thread(replace_stopped_worker, 0)
                await open_socket(ports[0], own, "public")
                live_subscriptions.append(await listener_pids_on_event_database())
                status, current = await asyncio.to_thread(native_http, ports[0], "/api/v1/public/orders/")
                assert status == 200 and current["results"][0]["id"] == receipt["batch"]["id"]
                status, receipt = await asyncio.to_thread(
                    native_http, ports[1], "/api/v1/public/orders/", payload(catalog_data),
                )
                assert status == 201
                third_event = await database_sync_to_async(committed_order)(receipt)
                publications.append((1, {1, 2}, third_event))
                third_frames = await order_frames(protocols[1:])
                deliveries.append((third_event, third_frames, 3))
                print(f"Native post-restart order event_id={third_event} frames={third_frames}")

                if container:
                    await asyncio.to_thread(restart_postgres_container, "stop", container)
                    try:
                        assert await order_frames(protocols[1:]) == [None, None, None]
                        assert {client.close_code for client in protocols[1:]} == {1013}
                    finally:
                        await asyncio.to_thread(restart_postgres_container, "start", container)
                    await await_database_and_released_leases()
                    assert not await listener_pids_on_event_database()
                    recovered = [
                        await open_socket(ports[0], own, "public"),
                        await open_socket(ports[1], waiter, "staff"),
                        await open_socket(ports[1], kitchen, "staff"),
                    ]
                    live_subscriptions.append(await listener_pids_on_event_database())
                    status, snapshot = await asyncio.to_thread(native_http, ports[0], "/api/v1/public/orders/")
                    assert status == 200 and snapshot["results"][0]["id"] == receipt["batch"]["id"]
                    item = receipt["batch"]["items"][0]["id"]
                    status, updated = await asyncio.to_thread(
                        native_http, ports[1], f"/api/v1/staff/items/{item}/status/",
                        {"expected_status": "NEW", "status": "ACCEPTED", "idempotency_key": str(uuid4())}, kitchen,
                    )
                    assert status == 200 and updated["status"] == "ACCEPTED"
                    event = await database_sync_to_async(
                        lambda: DomainEvent.objects.get(kind="ITEM_STATUS_CHANGED").id
                    )()
                    publications.append((1, {1, 2}, str(event)))
                    expected = {"type": "refresh", "kind": "ITEM_STATUS_CHANGED", "event_id": str(event)}
                    assert await order_frames(recovered) == [expected] * 3
                    for client in recovered:
                        client.sendClose()
                    assert await order_frames(recovered) == [None, None, None]
                    await await_database_and_released_leases()
                    assert not await listener_pids_on_event_database()
                    print(f"Nginx WSS recovered after PostgreSQL restart; event_id={event}; no active listeners")
            finally:
                for protocol in protocols:
                    protocol.sendClose()
                for transport in transports:
                    transport.close()
                await asyncio.sleep(0.1)

        asyncio.run(scenario())
    finally:
        if proxy:
            stop_worker(proxy)
        for process in processes:
            stop_worker(process)
        if directory:
            directory.cleanup()
        worker_logs = []
        for log in logs:
            records = []
            log.seek(0)
            for line in log:
                if not line.startswith("{"):
                    continue
                record = json.loads(line)
                if record.get("logger") == "tapserve.realtime":
                    records.append(record)
                    print(json.dumps(record))
            log.close()
            worker_logs.append(records)

    # On Windows the venv launcher PID can differ from the Python process serving Daphne.
    ready = []
    renewed = []
    for worker_index, records in enumerate(worker_logs):
        subscriptions = [record for record in records if record["event"] == "notification_listener_ready"]
        assert len(subscriptions) == (2 if container and worker_index in {1, 2} else 1)
        ready.append(subscriptions[0])
        renewed.extend(subscriptions[1:])
    assert len({record["process_id"] for record in ready}) == 3
    assert len({record["database_pid"] for record in ready}) == 3
    assert {record["notification_channel"] for record in ready + renewed} == {channel}
    initial, final = live_subscriptions[:2]
    original_a, original_b, restarted_a = [record["database_pid"] for record in ready]
    assert {original_a, original_b} <= initial
    assert {restarted_a, original_b} <= final
    assert original_a not in final
    if container:
        assert {record["database_pid"] for record in renewed} == live_subscriptions[2]
        assert len(live_subscriptions[2]) == 2

    missing = []
    for origin, workers, event_id in publications:
        trace = [
            (index, record["event"])
            for index, records in enumerate(worker_logs)
            for record in records if str(record.get("event_id")) == event_id
        ]
        assert {index for index, phase in trace if phase == "notification_committed"} == {origin}
        for phase in ("notification_received", "notification_dispatch", "notification_sent"):
            actual = {index for index, logged in trace if logged == phase}
            if actual != workers:
                missing.append(f"event={event_id} phase={phase} expected={workers} actual={actual}")
    for event_id, frames, count in deliveries:
        expected = {"type": "refresh", "kind": "ORDER_CREATED", "event_id": event_id}
        if frames != [expected] * count:
            missing.append(f"event={event_id} missing or unexpected WebSocket frames")
    assert not missing, "\n".join(missing)
