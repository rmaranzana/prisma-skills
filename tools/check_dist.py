"""Comprueba el instalador, los artefactos y la ejecución aislada."""
from argparse import ArgumentParser
from decimal import Decimal
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from build import BUNDLE, ROOT
from install import SKILLS, verify_digest

OFFLINE = """
import pathlib, runpy, sys

def block_network(event, args):
    if event.startswith("socket."):
        raise RuntimeError("La prueba bloquea el acceso a la red.")

sys.addaudithook(block_network)
script = pathlib.Path(sys.argv[1])
sys.path.insert(0, str(script.parent))
sys.argv = sys.argv[1:]
runpy.run_path(str(script), run_name="__main__")
"""


def run(script, *args, cwd, code=0):
    process = subprocess.run([sys.executable, "-X", "utf8", "-I", "-c", OFFLINE, str(script), *map(str, args)],
                             cwd=cwd, capture_output=True, encoding="utf-8", timeout=25)
    if process.returncode != code:
        raise ValueError(f"{script.name} {args[0]}: {process.stderr}")
    return process.stdout + process.stderr


def check(dist):
    dist = dist.resolve()
    manifest = dist / "SHA256SUMS"
    installer = dist / "install-prisma.py"
    zips = {f"{name}.zip" for name in SKILLS} | {BUNDLE}
    names = zips | {installer.name}
    lines = manifest.read_text(encoding="ascii").splitlines()
    if len(lines) != len(names) or {line.split("  ", 1)[-1] for line in lines} != names:
        raise ValueError("El manifiesto no corresponde a esta distribución.")
    for name in sorted(names):
        verify_digest(dist / name, manifest)

    with ZipFile(dist / BUNDLE) as bundle:
        combined = set()
        for skill in sorted(SKILLS):
            package = dist / f"{skill}.zip"
            with ZipFile(package) as individual, TemporaryDirectory(prefix="prisma-skill-") as tmp:
                sandbox = Path(tmp)
                for entry in individual.namelist():
                    if not entry.startswith(f"{skill}/") or individual.read(entry) != bundle.read(entry):
                        raise ValueError(f"Entrada incorrecta en {package.name}")
                    combined.add(entry)
                options = ("--client", "codex", "--project", sandbox)
                run(installer, *options, "install", package, cwd=sandbox)
                install_path = sandbox / ".agents/skills" / skill
                case = install_path / "assets/ciencias-c01.json"
                script = install_path / "scripts/prisma.py"
                payload = json.loads(run(script, "calculate", "--input", case, cwd=sandbox))
                profile = payload["profile"]
                if (payload["state"], Decimal(profile["Q0"]).quantize(Decimal("0.01")),
                    Decimal(profile["Q"]), profile["category"]) != (
                    "emittable", Decimal("6.84"), Decimal(6), "Producto viable"
                ):
                    raise ValueError(f"Resultado incorrecto en {package.name}")
                report = run(script, "report", "--input", case, cwd=sandbox)
                if "Continuar con condiciones" not in report or "Q0 = 6.84" not in report:
                    raise ValueError(f"Informe incorrecto en {package.name}")
                missing = run(script, "validate", "--input", sandbox / "missing.json", cwd=sandbox, code=2)
                if "PRISMA:" not in missing:
                    raise ValueError(f"Diagnóstico ausente en {package.name}")
                exists = run(installer, *options, "install", package, cwd=sandbox, code=2)
                if "Usá --replace" not in exists:
                    raise ValueError(f"Error ilegible al reinstalar {skill}")
                run(installer, *options, "install", package, "--replace", cwd=sandbox)
                run(installer, *options, "uninstall", skill, cwd=sandbox)
                if install_path.exists():
                    raise ValueError(f"No se desinstaló {skill}")
                print(f"{package.name}: instalación, cálculo, informe, errores y desinstalación sin red")
        if combined != set(bundle.namelist()) or len(combined) != len(bundle.namelist()):
            raise ValueError("El bundle difiere de la unión de los ZIPs individuales.")
    with TemporaryDirectory(prefix="prisma-repro-") as tmp:
        subprocess.run([sys.executable, str(ROOT / "tools/build.py"), "--output", tmp], check=True)
        for name in names:
            verify_digest(Path(tmp) / name, manifest)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--dist", type=Path, default=ROOT / "dist")
    check(parser.parse_args().dist)
