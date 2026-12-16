"""Construye los directorios instalables y ZIPs reproducibles."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
import subprocess
import tomllib
from zipfile import ZIP_STORED, ZipFile, ZipInfo

from install import SKILLS

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "skills"
VERSION = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
BUNDLE = f"prisma-skills-{VERSION}.zip"
LAUNCHER = b"""from prisma_core.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
"""


def check_skill(name, files):
    document = files["SKILL.md"].decode("utf-8")
    parts = document.split("---\n", 2)
    if len(parts) != 3 or parts[0]:
        raise ValueError(f"Frontmatter inválido en {name}")
    header, body = parts[1:]
    expected = f"name: {name}"
    desc = re.search(r"^description: (.+)$", header, re.M)
    if expected not in header.splitlines() or not desc or len(desc[1]) > 1024:
        raise ValueError(f"Nombre o descripción inválidos en {name}")
    for reference in re.findall(r"\]\(((?:references|assets|scripts)/[^()]+)\)", body):
        if reference not in files:
            raise ValueError(f"Recurso faltante en {name}: {reference}")


def write_zip(path, files):
    with ZipFile(path, "w", compression=ZIP_STORED) as archive:
        for name, content in sorted(files.items()):
            entry = ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, content)


def skill_packages():
    manifest = (ROOT / "sources/manifest.json").read_bytes()
    if json.loads(manifest)["software"] != VERSION:
        raise ValueError("El manifiesto y el software deben indicar la misma versión.")
    common = {"scripts/prisma.py": LAUNCHER, "assets/manifest.json": manifest,
              "assets/ciencias-c01.json": (ROOT / "tests/fixtures/ciencias-c01.json").read_bytes()}
    for src, dest, pattern in (
        ("core/prisma_core", "scripts/prisma_core", "*.py"),
        ("core", "assets", "*.json"),
        ("core/schemas", "assets", "*.json"),
        ("skills/_shared/references", "references", "*.md"),
    ):
        for path in (ROOT / src).glob(pattern):
            common[f"{dest}/{path.name}"] = path.read_bytes()
    for name in ("LICENSE", "NOTICE.md", "CITATION.cff"):
        common[name] = (ROOT / name).read_bytes()
    paths = {path.parent.name: path for path in SOURCE.glob("*/SKILL.md")}
    if set(paths) != SKILLS:
        raise ValueError("La distribución requiere exactamente las seis Skills.")
    packages = {}
    for name, path in sorted(paths.items()):
        files = common | {"SKILL.md": path.read_bytes()}
        for reference in path.parent.glob("references/*.md"):
            relative = f"references/{reference.name}"
            if relative not in common:
                files[relative] = reference.read_bytes()
        check_skill(name, files)
        packages[name] = files
    return packages


def build(output, require_validator=False):
    validator = shutil.which("skills-ref")
    if require_validator and not validator:
        raise ValueError("Instalá skills-ref antes de validar paquetes para release.")
    packages = skill_packages()
    output.mkdir(parents=True, exist_ok=True)
    bundle, archives = {}, []
    for name, files in packages.items():
        installed = output / "instalables" / name
        for relative, content in files.items():
            destination = installed / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(content)
        if validator:
            subprocess.run([validator, "validate", str(installed)], check=True)
        entries = {f"{name}/{relative}": content for relative, content in files.items()}
        bundle.update(entries)
        archive = output / f"{name}.zip"
        write_zip(archive, entries)
        archives.append(archive)
    archive = output / BUNDLE
    write_zip(archive, bundle)
    installer = output / "install-prisma.py"
    shutil.copyfile(ROOT / "tools/install.py", installer)
    files = [*archives, archive, installer]
    (output / "SHA256SUMS").write_text("".join(
        f"{sha256(path.read_bytes()).hexdigest()}  {path.name}\n" for path in sorted(files)
    ), encoding="ascii", newline="\n")
    print(f"{len(packages)} Skills y {len(files) - 1} ZIPs en {output}")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "dist")
    parser.add_argument("--require-validator", action="store_true")
    args = parser.parse_args()
    build(args.output, args.require_validator)
