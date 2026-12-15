"""Construye los directorios instalables y ZIPs determinísticos."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import re
import shutil
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
LAUNCHER = b"""from prisma_core.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
"""


def check_skill(path, files):
    document = files["SKILL.md"].decode("utf-8")
    parts = document.split("---\n", 2)
    if len(parts) != 3 or parts[0]:
        raise ValueError(f"Frontmatter inválido en {path.name}")
    header, body = parts[1:]
    name = re.search(r"^name: ([a-z0-9]+(?:-[a-z0-9]+)*)$", header, re.M)
    desc = re.search(r"^description: (.+)$", header, re.M)
    if not name or name[1] != path.name or len(name[1]) > 64 or not desc or len(desc[1]) > 1024:
        raise ValueError(f"Nombre o descripción inválidos en {path.name}")
    for reference in re.findall(r"\]\(((?:references|assets)/[^()]+)\)", body):
        if reference not in files:
            raise ValueError(f"Recurso faltante en {path.name}: {reference}")


def write_zip(path, files):
    with ZipFile(path, "w", compression=ZIP_DEFLATED, compresslevel=9) as archive:
        for name, content in sorted(files.items()):
            entry = ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, content, compress_type=ZIP_DEFLATED, compresslevel=9)


def build(output):
    common = {"scripts/prisma.py": LAUNCHER}
    for path in (ROOT / "core/prisma_core").glob("*.py"):
        common[f"scripts/prisma_core/{path.name}"] = path.read_bytes()
    for path in (ROOT / "core").glob("*.json"):
        common[f"assets/{path.name}"] = path.read_bytes()
    for path in (ROOT / "core/schemas").glob("*.json"):
        common[f"assets/{path.name}"] = path.read_bytes()
    for path in (SKILLS / "_shared/references").glob("*.md"):
        common[f"references/{path.name}"] = path.read_bytes()
    for name in ("LICENSE", "NOTICE.md", "CITATION.cff"):
        common[name] = (ROOT / name).read_bytes()
    common["assets/manifest.json"] = (ROOT / "sources/manifest.json").read_bytes()

    paths = sorted(SKILLS.glob("*/SKILL.md"))
    if len(paths) != 6:
        raise ValueError("Se esperan seis Skills.")
    output.mkdir(parents=True, exist_ok=True)
    bundle, archives = {}, []
    installed = output / "instalables"
    for path in paths:
        name = path.parent.name
        files = common | {"SKILL.md": path.read_bytes()}
        check_skill(path.parent, files)
        for relative, content in files.items():
            destination = installed / name / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(content)
        entries = {f"{name}/{relative}": content for relative, content in files.items()}
        bundle.update(entries)
        archive = output / f"{name}.zip"
        write_zip(archive, entries)
        archives.append(archive)
    archive = output / "prisma-skills-0.1.0.zip"
    write_zip(archive, bundle)
    archives.append(archive)
    (output / "SHA256SUMS").write_text("".join(
        f"{sha256(path.read_bytes()).hexdigest()}  {path.name}\n" for path in sorted(archives)
    ), encoding="ascii")
    if validator := shutil.which("skills-ref"):
        import subprocess
        for path in paths:
            subprocess.run([validator, "validate", str(installed / path.parent.name)], check=True)
    print(f"{len(paths)} Skills y {len(archives)} ZIPs en {output}")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "dist")
    build(parser.parse_args().output)
