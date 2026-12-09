"""Real database and product-media round trip for the disposable CI service."""

import os
import runpy
from pathlib import Path
from uuid import uuid4

import psycopg
import pytest
from django.db import connection
from django.test import override_settings
from psycopg import sql

from apps.access.models import ServicePoint
from apps.access.services import cipher
from apps.catalog.models import ProductPhoto
from apps.orders.models import ProductionAssignment
from tests.test_settlement import open_session, receipt
from tests.test_v2_menu import upload


@pytest.mark.django_db(transaction=True)
def test_group1_backup_restores_database_media_and_ciphertext(
    identity_data, point_data, catalog_data, monkeypatch,
):
    settings = connection.settings_dict
    assert os.environ.get("TAPSERVE_GROUP1_RESTORE") == "1"
    assert settings["HOST"] == "127.0.0.1" and settings["NAME"] == "tapserve_lab"
    source = settings["NAME"]
    destination = "tapserve_lab_" + uuid4().hex
    root = Path(__file__).resolve().parents[2]
    bundle = runpy.run_path(str(root / "deploy/recovery_bundle.py"))
    restore = runpy.run_path(str(root / "deploy/lab_backup.py"))["main"]
    temporary = Path(os.environ["TAPSERVE_RESTORE_WORKDIR"]).resolve(strict=True) / destination
    private_mode = 0o700 if os.name == "posix" else 0o777
    temporary.mkdir(mode=private_mode)
    media, backups, restored_media = [temporary / name for name in ("media", "backup", "restored")]
    for directory in (media, backups):
        directory.mkdir(mode=private_mode)

    ProductionAssignment.objects.create(staff=identity_data[1], sector=catalog_data[2])
    public, admin, session = open_session(point_data, catalog_data, identity_data)
    assert receipt(admin, session, point_data[0]).status_code == 200
    product = catalog_data[3]
    with override_settings(MEDIA_ROOT=media):
        result = upload(admin, f"/api/v1/admin/products/{product.id}/photos/")
        assert result.status_code == 201
    photo = ProductPhoto.objects.get(product=product)
    expected_image = (media / photo.image_key).read_bytes()
    statement_url = f"/api/v1/staff/sessions/{session.id}/statement/"
    expected_statement = admin.get(statement_url).json()
    expected_orders = public.get("/api/v1/public/orders/").json()
    assert expected_orders["count"] == 1

    for variable, value in {
        "PGHOST": settings["HOST"], "PGPORT": settings["PORT"], "PGUSER": settings["USER"],
        "PGPASSWORD": settings["PASSWORD"], "PGDATABASE": source,
    }.items():
        monkeypatch.setenv(variable, str(value))
    package = backups / bundle["backup"](
        backups, media, os.environ["TAPSERVE_RESTORE_REVISION"], "synthetic-ci-v1",
    )
    assert bundle["verify"](package)["key_reference"] == "synthetic-ci-v1"
    with psycopg.connect(autocommit=True) as database:
        database.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(destination)))
    monkeypatch.setenv("PGDATABASE", destination)
    monkeypatch.setenv("TAPSERVE_BACKUP_LAB", destination)
    restore(["restore", str(package / "database.dump"), "--confirm-database", destination])
    bundle["restore_media"](package, restored_media)

    connection.close()
    settings["NAME"] = destination
    try:
        point = ServicePoint.objects.get(id=point_data[0].id)
        assert cipher().decrypt(bytes(point.token_ciphertext)).decode() == point_data[1]
        assert admin.get(statement_url).json() == expected_statement
        assert public.get("/api/v1/public/orders/").json() == expected_orders
        with override_settings(MEDIA_ROOT=restored_media):
            url = f"/api/v1/public/products/{product.id}/photos/{photo.id}/"
            response = public.get(url)
            assert response.status_code == 200 and response["Content-Type"] == "image/webp"
            assert b"".join(response.streaming_content) == expected_image
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT tgname FROM pg_trigger WHERE NOT tgisinternal "
                "AND tgrelid IN ('orders_domainevent'::regclass, 'orders_externalreceipt'::regclass)"
            )
            assert {"domain_notify", "external_receipt_guard"} <= {row[0] for row in cursor.fetchall()}
    finally:
        connection.close()
        settings["NAME"] = source
