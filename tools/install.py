"""Instala paquetes PRISMA verificados en un proyecto local."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path, PurePosixPath, PureWindowsPath
import json
import shutil
import sys
from tempfile import TemporaryDirectory
from zipfile import BadZipFile, ZipFile

CLIENTS = {"codex": ".agents/skills", "claude-code": ".claude/skills",
           "gemini": ".gemini/skills", "antigravity": ".agents/skills"}
SKILLS = {"prisma-audit", "prisma-compare", "prisma-design", "prisma-evaluate",
          "prisma-improve", "prismax-evaluate"}
FILES = {"SKILL.md", "LICENSE", "NOTICE.md", "CITATION.cff"}


def installed_prisma(path, name):
    if path.is_symlink() or not path.is_dir():
        return False
    try:
        manifest = path / "assets/manifest.json"
        if manifest.is_symlink() or manifest.parent.is_symlink():
            return False
        metadata = json.loads(manifest.read_text(encoding="utf-8"))
        return metadata["doi"] == "10.5281/zenodo.24211785" and path.name == name
    except (OSError, KeyError, ValueError, TypeError):
        return False


def verify_digest(package, checksum):
    lines = checksum.read_text(encoding="ascii").splitlines()
    matches = [line.split("  ", 1)[0] for line in lines if line.endswith("  " + package.name)]
    if len(matches) != 1:
        raise ValueError("El manifiesto debe identificar el ZIP una sola vez.")
    with package.open("rb") as stream:
        digest = sha256()
        for block in iter(lambda: stream.read(65536), b""):
            digest.update(block)
    if digest.hexdigest() != matches[0]:
        raise ValueError("El ZIP no coincide con el SHA-256 del manifiesto.")


def extract(package, checksum, stage):
    if not package.is_file() or package.stat().st_size > 10 * 1024 * 1024:
        raise ValueError("El paquete debe ser un archivo ZIP de hasta 10 MiB.")
    verify_digest(package, checksum)
    with ZipFile(package) as archive:
        entries = archive.infolist()
        if len(entries) > 300 or sum(entry.file_size for entry in entries) > 10 * 1024 * 1024:
            raise ValueError("El ZIP supera los límites de tamaño o cantidad de archivos.")
        seen = set()
        names = set()
        for entry in entries:
            posix = PurePosixPath(entry.filename)
            parts = posix.parts
            special = (entry.external_attr >> 16) & 0o170000
            if (
                len(parts) < 2 or parts[0] not in SKILLS or str(posix) != entry.filename
                or any(not part.isascii() or not part or part in (".", "..") or PureWindowsPath(part).is_reserved() or part.endswith((".", " "))
                       or any(not (char.isalnum() or char in "._-") for char in part) for part in parts)
                or posix.is_absolute() or special not in (0, 0o100000)
                or (len(parts) == 2 and parts[1] not in FILES)
                or (len(parts) > 2 and parts[1] not in ("assets", "scripts", "references"))
                or entry.filename.casefold() in seen
            ):
                raise ValueError("El ZIP contiene una ruta o un archivo no admitido.")
            seen.add(entry.filename.casefold())
            names.add(parts[0])
            path = stage.joinpath(*parts)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(archive.read(entry))
    if not names or any(
        not installed_prisma(stage / name, name)
        or not (stage / name / "SKILL.md").is_file()
        or not (stage / name / "scripts/prisma.py").is_file() for name in names
    ):
        raise ValueError("El ZIP no contiene una distribución PRISMA completa.")
    return names


def install(package, checksum, target, replace=False):
    target.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".prisma-install-", dir=target) as temp:
        stage = Path(temp)
        names = extract(package, checksum, stage)
        for name in names:
            dest = target / name
            if (dest.exists() or dest.is_symlink()) and not (replace and installed_prisma(dest, name)):
                raise ValueError(f"{name} ya existe. Usá --replace para actualizar una instalación PRISMA.")
        written = []
        backups = {}
        try:
            for name in sorted(names):
                dest = target / name
                if dest.exists():
                    backup = stage / f"backup-{name}"
                    dest.rename(backup)
                    backups[dest] = backup
                (stage / name).rename(dest)
                written.append(dest)
        except OSError:
            for dest in written:
                shutil.rmtree(dest)
            for dest, backup in backups.items():
                backup.rename(dest)
            raise
    return sorted(names)


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--client", choices=CLIENTS, required=True)
    parser.add_argument("--project", type=Path, default=Path.cwd())
    commands = parser.add_subparsers(dest="command", required=True)
    add = commands.add_parser("install")
    add.add_argument("zip", type=Path)
    add.add_argument("--checksum", type=Path)
    add.add_argument("--replace", action="store_true")
    remove = commands.add_parser("uninstall")
    remove.add_argument("skills", nargs="+", choices=sorted(SKILLS))
    args = parser.parse_args()
    project = args.project.resolve()
    target = project / CLIENTS[args.client]
    try:
        if not target.resolve().is_relative_to(project):
            raise ValueError("La carpeta de Skills debe permanecer dentro del proyecto.")
        if args.command == "install":
            names = install(args.zip, args.checksum or args.zip.with_name("SHA256SUMS"), target, args.replace)
        else:
            names = sorted(set(args.skills))
            if any(not installed_prisma(target / name, name) for name in names):
                raise ValueError("Solo se pueden quitar carpetas instaladas de PRISMA.")
            for name in names:
                shutil.rmtree(target / name)
    except (ValueError, OSError, BadZipFile) as exc:
        parser.exit(2, f"PRISMA: {exc}\n" if isinstance(exc, ValueError) else "PRISMA: revisar el ZIP y sus permisos.\n")
    print(" · ".join(names))


if __name__ == "__main__":
    main()
