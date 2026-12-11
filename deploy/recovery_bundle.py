"""Create and verify a PostgreSQL and media bundle from a quiesced deployment."""

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import tarfile
import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path

COMPONENTS = ("database.dump", "media.tar")


def checksum(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def media_members(root):
    for directory, dirs, files in os.walk(root):
        for name in sorted(dirs + files):
            child = Path(directory) / name
            if child.is_symlink() or child.is_junction() or not (child.is_file() or child.is_dir()):
                raise ValueError("Unsupported object in media snapshot")
            yield child


def verify(bundle):
    manifest_path = bundle / "manifest.json"
    if manifest_path.is_symlink() or manifest_path.stat().st_size > 16384:
        raise ValueError("Invalid recovery manifest")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest["version"] != 1 or set(manifest["sha256"]) != set(COMPONENTS):
        raise ValueError("Missing required recovery components")
    for name in COMPONENTS:
        file = bundle / name
        if file.is_symlink() or not file.is_file() or checksum(file) != manifest["sha256"][name]:
            raise ValueError("Recovery checksum mismatch")
    return manifest


def backup(destination, media, revision, key_reference):
    if not re.fullmatch(r"[a-f0-9]{40}", revision):
        raise ValueError("Use the full Git revision")
    if not re.fullmatch(r"[A-Za-z0-9_.:-]{1,100}", key_reference):
        raise ValueError("Use an opaque reference to the separately protected key version")
    destination, media = destination.resolve(strict=True), media.resolve(strict=True)
    if not destination.is_dir() or not media.is_dir() or destination.is_relative_to(media):
        raise ValueError("Use a dedicated backup destination outside the media root")
    if os.name == "posix" and destination.stat().st_mode & 0o077:
        raise ValueError("Backup destination must be private (0700)")
    if not os.environ.get("PGDATABASE") and not os.environ.get("PGSERVICE"):
        raise ValueError("Set an explicit libpq database or service")
    dump = shutil.which("pg_dump")
    if dump is None:
        raise ValueError("pg_dump unavailable")
    now = datetime.now(UTC)
    name = now.strftime("tapserve-%Y%m%dT%H%M%SZ-") + uuid.uuid4().hex
    staging = destination / (".incomplete-" + uuid.uuid4().hex)
    # Windows inherits the ACL of the private destination; 0700 is enforced on POSIX.
    staging.mkdir(mode=0o700 if os.name == "posix" else 0o777)
    # A failed run leaves only an unpublished staging directory for operator inspection.
    subprocess.run(  # noqa: S603 - installed client and fixed arguments; credentials via libpq
        [dump, "--format=custom", "--no-password", "--file", str(staging / COMPONENTS[0])],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    with tarfile.open(staging / COMPONENTS[1], "w") as archive:
        for member in media_members(media):
            archive.add(member, arcname=member.relative_to(media).as_posix(), recursive=False)
    manifest = {
        "version": 1,
        "revision": revision,
        "created_at": now.isoformat(),
        "key_reference": key_reference,
        "sha256": {name: checksum(staging / name) for name in COMPONENTS},
    }
    (staging / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    verify(staging)
    staging.rename(destination / name)
    return name


def restore_media(bundle, target):
    verify(bundle)
    target.mkdir(mode=0o700 if os.name == 'posix' else 0o777, exist_ok=False)
    with tarfile.open(bundle / "media.tar", "r:") as archive:
        for member in archive:
            if not (member.isreg() or member.isdir()):
                raise ValueError("Unsupported object in recovery archive")
            archive.extract(member, path=target, filter="data")


def retention_candidates(destination, days):
    if days < 1:
        raise ValueError("Retention must be at least one day")
    cutoff = datetime.now(UTC) - timedelta(days=days)
    for entry in sorted(destination.iterdir()):
        if entry.is_symlink() or not entry.is_dir() or not re.fullmatch(
            r"tapserve-\d{8}T\d{6}Z-[a-f0-9]{32}", entry.name,
        ):
            continue
        manifest = verify(entry)
        if datetime.fromisoformat(manifest["created_at"]) < cutoff:
            yield entry.name


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    create = commands.add_parser("backup")
    create.add_argument("destination", type=Path)
    create.add_argument("media", type=Path)
    create.add_argument("--revision", required=True)
    create.add_argument("--key-reference", required=True)
    create.add_argument("--quiesced", action="store_true", required=True)
    check = commands.add_parser("verify")
    check.add_argument("bundle", type=Path)
    restore = commands.add_parser("restore-media")
    restore.add_argument("bundle", type=Path)
    restore.add_argument("target", type=Path)
    retention = commands.add_parser("retention-candidates")
    retention.add_argument("destination", type=Path)
    retention.add_argument("--days", type=int, required=True)
    args = parser.parse_args()
    try:
        match args.command:
            case "backup":
                print("recovery_backup_completed", backup(
                    args.destination, args.media, args.revision, args.key_reference,
                ))
            case "verify":
                verify(args.bundle)
                print("recovery_checksums_verified")
            case "restore-media":
                restore_media(args.bundle, args.target)
                print("recovery_media_restored")
            case "retention-candidates":
                print(json.dumps(list(retention_candidates(args.destination, args.days))))
    except (KeyError, OSError, RuntimeError, ValueError, tarfile.TarError, subprocess.SubprocessError) as error:
        parser.exit(1, f"recovery_failed {type(error).__name__}\n")


if __name__ == "__main__":
    main()
