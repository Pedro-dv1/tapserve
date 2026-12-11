"""Disposable, loopback-only TLS on both sides of the realtime proxy."""

import asyncio
import shutil
import socket
import ssl
import subprocess
import time


def lab_executable(name):
    path = shutil.which(name)
    if path is None:
        raise RuntimeError(f"Missing Linux acceptance executable: {name}")
    return path


def loopback_port():
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


def generate_certificate(directory):
    certificate, key = directory / "test.crt", directory / "test.key"
    # ASVS V12: both hops verify a certificate generated for this run.
    subprocess.run(  # noqa: S603 - fixed command and temporary paths.
        [
            lab_executable("openssl"), "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "1",
            "-subj", "/CN=tapserve-upstream.test", "-addext",
            "subjectAltName=DNS:tapserve-upstream.test,IP:127.0.0.1",
            "-keyout", str(key), "-out", str(certificate),
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=20,
    )
    return certificate, key, ssl.create_default_context(cafile=str(certificate))


def start_proxy(directory, certificate, key, upstreams):
    routes = {port: loopback_port() for port in upstreams}
    # Separate loopback entries keep the target worker deterministic during failure injection.
    # Match the deployment example's TLS verification and sanitized WebSocket forwarding.
    servers = "\n".join(
        f"""
        server {{
            listen 127.0.0.1:{entry} ssl;
            server_name testserver;
            ssl_certificate {certificate};
            ssl_certificate_key {key};
            ssl_protocols TLSv1.2 TLSv1.3;
            location / {{
                proxy_http_version 1.1;
                proxy_set_header Host testserver;
                proxy_set_header X-TapServe-Client-IP $remote_addr;
                proxy_set_header Forwarded '';
                proxy_set_header X-Forwarded-For '';
                proxy_set_header X-Forwarded-Proto '';
                proxy_set_header X-Real-IP '';
                proxy_set_header Upgrade $http_upgrade;
                proxy_set_header Connection $tapserve_connection;
                proxy_buffering off;
                proxy_next_upstream off;
                proxy_ssl_server_name on;
                proxy_ssl_name tapserve-upstream.test;
                proxy_ssl_verify on;
                proxy_ssl_trusted_certificate {certificate};
                proxy_pass https://127.0.0.1:{upstream};
            }}
        }}
        """
        for upstream, entry in routes.items()
    )
    configuration = directory / "nginx.conf"
    configuration.write_text(
        "pid nginx.pid; error_log /dev/null crit; events {}\n"
        "http { access_log off; client_body_temp_path body; proxy_temp_path proxy;\n"
        "fastcgi_temp_path fastcgi; uwsgi_temp_path uwsgi; scgi_temp_path scgi;\n"
        "map $http_upgrade $tapserve_connection { default upgrade; '' close; }\n"
        + servers + "}\n", encoding="utf-8",
    )
    command = [lab_executable("nginx"), "-p", str(directory) + "/", "-c", str(configuration)]
    subprocess.run([*command, "-t"], check=True, timeout=10)  # noqa: S603
    process = subprocess.Popen(  # noqa: S603 - fixed executable and lab configuration.
        [*command, "-g", "daemon off;"], stdout=subprocess.DEVNULL,
    )
    return process, routes


def restart_postgres_container(action, container):
    subprocess.run(  # noqa: S603 - caller checks the isolated, runner-provided container ID.
        [lab_executable("docker"), action, container], check=True, timeout=30, stdout=subprocess.DEVNULL,
    )


async def wait_for_port(port):
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline:
        try:
            _, writer = await asyncio.open_connection("127.0.0.1", port)
            writer.close()
            await writer.wait_closed()
            return
        except ConnectionRefusedError:
            await asyncio.sleep(0.1)
    raise AssertionError(f"Loopback service did not bind to port {port}")
