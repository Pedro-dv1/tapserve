"""Backup/restore rehearsal for explicitly named, loopback-only disposable databases."""

import argparse
import ipaddress
import os
import re
import shutil
import subprocess
from pathlib import Path

import psycopg


def database_arguments(environment):
    name = environment.get("PGDATABASE", "")
    host = environment.get("PGHOST", "")
    port = environment.get("PGPORT", "")
    user = environment.get("PGUSER", "")
    if (
        environment.get("TAPSERVE_BACKUP_LAB") != name
        or not re.fullmatch(r"tapserve_lab_[0-9a-f]{32}", name)
        or not port.isdecimal()
        or not 1024 <= int(port) <= 65535
        or not re.fullmatch(r"[A-Za-z0-9_]{1,63}", user)
        or any(
            environment.get(key)
            for key in ("PGSERVICE", "PGSERVICEFILE", "PGHOSTADDR", "PGOPTIONS")
        )
    ):
        raise ValueError(
            "Only an explicitly confirmed disposable lab database is supported"
        )
    try:
        if not ipaddress.ip_address(host).is_loopback:
            raise ValueError("Database host must be a literal loopback address")
    except ValueError as error:
        raise ValueError("Database host must be a literal loopback address") from error
    return ["--host", host, "--port", port, "--username", user, "--dbname", name]


def executable(name):
    path = shutil.which(name)
    if path is None:
        raise ValueError(
            "Required PostgreSQL client executable is not installed: " + name
        )
    return path


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=["backup", "restore"])
    parser.add_argument("archive", type=Path)
    parser.add_argument("--confirm-database", required=True)
    args = parser.parse_args(argv)
    try:
        database = database_arguments(os.environ)
        if args.confirm_database != os.environ["PGDATABASE"]:
            raise ValueError("The confirmation must match the disposable database name")
        archive = args.archive.resolve()
        if args.operation == "backup":
            # ASVS V5: exclusive creation never overwrites an existing archive.
            with archive.open("xb") as output:
                subprocess.run(  # noqa: S603 - fixed client arguments, no shell or URI.
                    [
                        executable("pg_dump"),
                        *database,
                        "--format=custom",
                        "--no-password",
                    ],
                    stdout=output,
                    check=True,
                    timeout=300,
                )
        else:
            if not archive.is_file():
                raise ValueError("The lab archive must already exist")
            with (
                psycopg.connect(
                    host=os.environ["PGHOST"],
                    port=int(os.environ["PGPORT"]),
                    user=os.environ["PGUSER"],
                    dbname=os.environ["PGDATABASE"],
                    connect_timeout=5,
                ) as connection,
                connection.cursor() as cursor,
            ):
                cursor.execute(
                    "SELECT EXISTS (SELECT 1 FROM pg_class c JOIN pg_namespace n "
                    "ON n.oid=c.relnamespace WHERE n.nspname NOT LIKE 'pg_%' "
                    "AND n.nspname <> 'information_schema' "
                    "AND c.relkind IN ('r','p','v','m','S','f'))"
                )
                if cursor.fetchone()[0]:
                    raise ValueError(
                        "Restore requires an empty lab database; no --clean is used"
                    )
            subprocess.run(  # noqa: S603 - fixed client arguments, no shell or URI.
                [
                    executable("pg_restore"),
                    *database,
                    "--single-transaction",
                    "--exit-on-error",
                    "--no-owner",
                    "--no-privileges",
                    "--no-password",
                    str(archive),
                ],
                check=True,
                timeout=300,
            )
    except (ValueError, OSError, subprocess.SubprocessError, psycopg.Error) as error:
        # Do not print raw database/client errors; they can contain connection credentials.
        parser.exit(
            1, f"Lab {args.operation} refused or failed ({type(error).__name__}).\n"
        )
    print(
        f"Lab {args.operation} completed. Validate data, triggers and application flows separately."
    )


if __name__ == "__main__":
    main()
