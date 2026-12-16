"""Verifica los plugins extraídos y la instalación con Skills CLI."""
from argparse import ArgumentParser
from decimal import Decimal
import json
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from build import ROOT, VERSION, skill_packages
from check_dist import run
from install import verify_digest
from marketplaces import FORMATS, build, read_candidate, sync

DIST = ROOT / "dist/marketplaces"


def check_engine(root, name, expected):
    skill = root / name
    for path, data in expected.items():
        if (skill / path).read_bytes() != data:
            raise ValueError(f"El recurso instalado difiere del original: {name}/{path}")
    script = skill / "scripts/prisma.py"
    case = skill / "assets/ciencias-c01.json"
    result = json.loads(run(script, "calculate", "--input", case, cwd=skill))
    profile = result["profile"]
    if (result["state"], result["safety"], Decimal(profile["Q0"]).quantize(Decimal(".01")),
        Decimal(profile["Q"])) != ("emittable", "continue_with_conditions", Decimal("6.84"), Decimal("6")):
        raise ValueError(f"Resultado de Ciencias C01 incorrecto en {name}.")
    report = run(script, "report", "--input", case, cwd=skill)
    if "Q0 = 6.84" not in report or "Q = 6.00" not in report or "Continuar con condiciones" not in report:
        raise ValueError(f"Informe de Ciencias C01 incorrecto en {name}.")
    missing = run(script, "validate", "--input", skill / "inexistente.json", cwd=skill, code=2)
    if "PRISMA:" not in missing:
        raise ValueError(f"No se informó el error de expediente en {name}.")


def cursor_check(plugin, validator):
    # El validador oficial usa un marketplace con un directorio por plugin.
    # El ZIP para enviar conserva el formato de plugin individual en la raíz.
    with TemporaryDirectory(prefix="prisma-cursor-validation-") as temp:
        root = Path(temp)
        shutil.copytree(plugin, root / "plugins/prisma-skills")
        manifest = root / ".cursor-plugin/marketplace.json"
        manifest.parent.mkdir()
        manifest.write_text(json.dumps({
            "name": "prisma-validation", "owner": {"name": "Rodrigo Maranzana"},
            "plugins": [{"name": "prisma-skills", "source": "./plugins/prisma-skills",
                         "description": "Local validation"}],
        }), encoding="utf-8")
        subprocess.run(["node", str(validator.resolve())], cwd=root, check=True)


def check(dist, schema=None, cursor_validator=None, npx=False):
    skills, config = read_candidate()
    sync(skills, config, check=True)
    packages = skill_packages()
    with TemporaryDirectory(prefix="prisma-market-repro-") as temp:
        rebuilt = Path(temp)
        build(rebuilt, skills, config)
        for format_name in FORMATS:
            name = f"prisma-skills-{format_name}-{VERSION}.zip"
            archive = dist / name
            verify_digest(archive, dist / "SHA256SUMS")
            verify_digest(rebuilt / name, dist / "SHA256SUMS")
            with TemporaryDirectory(prefix=f"prisma-{format_name}-") as extracted:
                plugin = Path(extracted)
                # Solo se extrae el ZIP recién comparado con el generado desde estas fuentes.
                with ZipFile(archive) as package:
                    package.extractall(plugin)
                for path, value in config[format_name].items():
                    if (plugin / path).read_bytes() != value:
                        raise ValueError(f"Manifiesto inesperado en {name}: {path}")
                for skill, expected in packages.items():
                    check_engine(plugin / "skills", skill, expected)
                if schema and format_name == "openai":
                    from jsonschema import validate
                    validate(json.loads((plugin / "plugin.json").read_text(encoding="utf-8")),
                             json.loads(schema.read_text(encoding="utf-8")))
                if cursor_validator and format_name == "cursor":
                    cursor_check(plugin, cursor_validator)
                print(f"{format_name}: seis motores aislados, resultado C01, informe y errores verificados")
    if npx:
        with TemporaryDirectory(prefix="prisma-skills-cli-") as temp:
            root = Path(temp)
            subprocess.run(["git", "init", "-qb", "main"], cwd=root, check=True)
            subprocess.run([
                "npx", "--yes", "skills@1.11.0", "add", str(ROOT), "--skill", "*",
                "--agent", "codex", "--copy", "--yes", "--no-telemetry", "--no-config",
                "--no-lockfile", "--no-gitignore",
            ], cwd=root, check=True)
            installed = root / ".agents/skills"
            if set(path.name for path in installed.iterdir() if path.is_dir()) != packages.keys():
                raise ValueError("Skills CLI debe instalar las seis Skills.")
            for skill, expected in packages.items():
                check_engine(installed, skill, expected)
            print("Skills CLI: las seis carpetas instaladas ejecutan Ciencias C01 sin red.")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--dist", type=Path, default=DIST)
    parser.add_argument("--openai-schema", type=Path)
    parser.add_argument("--cursor-validator", type=Path)
    parser.add_argument("--npx", action="store_true")
    args = parser.parse_args()
    check(args.dist, args.openai_schema, args.cursor_validator, args.npx)
