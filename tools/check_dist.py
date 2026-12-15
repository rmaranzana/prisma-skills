"""Comprueba la identidad y la ejecución aislada de los paquetes."""
from hashlib import sha256
import json
from pathlib import Path, PurePosixPath
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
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


def check():
    entries = dict(line.split("  ", 1)[::-1] for line in
                   (DIST / "SHA256SUMS").read_text(encoding="ascii").splitlines())
    if len(entries) != 7:
        raise ValueError("Se esperaban siete ZIPs en el manifiesto.")
    bundle_name = "prisma-skills-0.1.0.zip"
    for name, digest in entries.items():
        if sha256((DIST / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Hash incorrecto: {name}")
    with ZipFile(DIST / bundle_name) as bundle:
        for name in sorted(entries.keys() - {bundle_name}):
            skill = Path(name).stem
            with TemporaryDirectory(prefix="prisma-skill-") as tmp, ZipFile(DIST / name) as archive:
                sandbox = Path(tmp)
                for entry in archive.namelist():
                    relative = PurePosixPath(entry)
                    if relative.is_absolute() or ".." in relative.parts or relative.parts[0] != skill:
                        raise ValueError(f"Ruta inválida en {name}")
                    if archive.read(entry) != bundle.read(entry):
                        raise ValueError(f"El bundle difiere en {entry}")
                archive.extractall(sandbox)
                case = sandbox / "ciencias.json"
                case.write_bytes((ROOT / "tests/fixtures/ciencias-c01.json").read_bytes())
                script = sandbox / skill / "scripts/prisma.py"
                payload = json.loads(subprocess.check_output(
                    [sys.executable, "-I", "-c", OFFLINE, str(script), "calculate", "--input", str(case)],
                    cwd=sandbox, text=True,
                ))
                if payload["state"] != "emittable" or payload["profile"]["Q"] != "6":
                    raise ValueError(f"Resultado incorrecto en {name}")
                print(f"{name}: C01 reproducido sin red")
    with TemporaryDirectory(prefix="prisma-repro-") as tmp:
        subprocess.run([sys.executable, str(ROOT / "tools/build.py"), "--output", tmp], check=True)
        for name, digest in entries.items():
            if sha256((Path(tmp) / name).read_bytes()).hexdigest() != digest:
                raise ValueError(f"El ZIP no se reprodujo: {name}")


if __name__ == "__main__":
    check()
