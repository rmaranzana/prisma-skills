"""Prepara los plugins y sincroniza las carpetas para Skills CLI."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import struct

from build import ROOT, SKILLS, VERSION, skill_packages, write_zip

CATALOG = ROOT / "distribution/listing.json"
SCHEMA = "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
ICON = "media/plugin-icon.png"
FORMATS = ("openai", "anthropic", "cursor")


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def listing():
    return json.loads(CATALOG.read_text(encoding="utf-8"))


def manifests(metadata):
    repo = metadata["repository"]
    name = metadata["name"]
    author = {"name": metadata["author"]}
    locales = metadata["locales"]
    english = locales["en-US"]
    privacy_url = f"{repo}/blob/main/docs/privacy.md"
    support_url = f"{repo}/issues"
    documentation_url = f"{repo}/blob/main/docs/quickstart.en.md"
    # SPDX permite expresar que el paquete agrega componentes con ambas licencias.
    common = {"name": name, "version": VERSION, "author": author,
              "description": english["description"], "homepage": repo,
              "repository": repo, "license": "MIT AND CC-BY-4.0", "keywords": metadata["keywords"]}
    interface = {
        "displayName": metadata["displayName"], "shortDescription": english["subtitle"],
        "longDescription": english["description"], "developerName": metadata["author"],
        "category": metadata["category"], "capabilities": ["Evidence review", "Local scoring"],
        "websiteURL": repo, "supportURL": support_url, "privacyPolicyURL": privacy_url,
        "defaultPrompt": english["prompts"], "composerIcon": f"./{ICON}", "logo": f"./{ICON}",
        "brandColor": "#355872", "brandColorDark": "#a2c7e1",
    }
    translations = {locale: {"subtitle": text["subtitle"], "description": text["description"]}
                    for locale, text in locales.items()}
    publication = {"translations": translations}
    openai = {"interface": interface, "publication": publication}
    catalog = {"name": name, "owner": author,
               "metadata": {"description": english["subtitle"]},
               "plugins": [{"name": name, "source": "./"}]}
    return {
        "openai": {
            "plugin.json": {"$schema": SCHEMA, **common, "extensions": {"com.openai": openai}},
            ".codex-plugin/plugin.json": {**common, "skills": "./skills/", "interface": interface,
                                         "extensions": {"com.openai": {"publication": publication}}},
        },
        "anthropic": {
            ".claude-plugin/plugin.json": {**common, "icon": f"./{ICON}",
                                           "documentationUrl": documentation_url,
                                           "supportUrl": support_url, "privacyPolicyUrl": privacy_url},
            ".claude-plugin/marketplace.json": catalog,
        },
        "cursor": {
            ".cursor-plugin/plugin.json": {**common, "displayName": metadata["displayName"], "logo": ICON},
        },
    }


def validate_listing(metadata, icon):
    for language, fields in metadata["locales"].items():
        if not (0 < len(fields["subtitle"]) <= 30 and 0 < len(fields["description"]) <= 4000
                and 0 < len(fields["prompts"]) <= 3 and len(set(fields["prompts"])) == len(fields["prompts"])
                and all(0 < len(prompt) <= 128 for prompt in fields["prompts"])):
            raise ValueError(f"Metadatos fuera de los límites del directorio para {language}.")
    if icon[:8] != b"\x89PNG\r\n\x1a\n" or len(icon) > 5 * 1024 * 1024:
        raise ValueError("El icono debe ser un PNG de hasta 5 MiB.")
    width, height = struct.unpack(">II", icon[16:24])
    if width != height or not 48 <= width <= 4096:
        raise ValueError("El icono debe ser cuadrado y tener entre 48 y 4096 píxeles por lado.")


def write_files(root, entries):
    for relative, data in entries.items():
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)


def read_candidate():
    metadata = listing()
    icon = (ROOT / ICON).read_bytes()
    validate_listing(metadata, icon)
    skills = {f"skills/{name}/{relative}": data for name, package in skill_packages().items()
              for relative, data in package.items()}
    config = {provider: {path: json_bytes(value) for path, value in files.items()}
              for provider, files in manifests(metadata).items()}
    return skills, config


def sync(skills, config, check=False):
    entries = skills | {path: data for files in config.values() for path, data in files.items()}
    mismatches = [path for path, content in entries.items()
                  if not (ROOT / path).is_file() or (ROOT / path).read_bytes() != content]
    obsolete = []
    for name in sorted(SKILLS):
        for folder in ("assets", "scripts"):
            for path in (ROOT / "skills" / name / folder).rglob("*"):
                relative = path.relative_to(ROOT).as_posix()
                if path.is_file() and path.suffix != ".pyc" and relative not in entries:
                    obsolete.append(relative)
    if obsolete:
        raise ValueError("Revisá los archivos inesperados en las carpetas generadas: " + ", ".join(sorted(obsolete)))
    if check and mismatches:
        raise ValueError("Regenerá con python tools/marketplaces.py --sync: " + ", ".join(mismatches))
    if not check:
        write_files(ROOT, {path: entries[path] for path in mismatches})


def build(output, skills, config):
    common = skills | {path: (ROOT / path).read_bytes()
                       for path in (ICON, "LICENSE", "NOTICE.md", "CITATION.cff", "README.md", "README.en.md")}
    # Conserva los enlaces locales de los README en los ZIPs.
    for folder in ("docs", "media"):
        for path in (ROOT / folder).rglob("*"):
            if path.is_file():
                common[path.relative_to(ROOT).as_posix()] = path.read_bytes()
    common["distribution/listing.json"] = CATALOG.read_bytes()
    archives = []
    for provider in FORMATS:
        files = common | config[provider]
        # El ZIP para Anthropic se usa para pruebas locales. El portal lee el manifiesto desde GitHub.
        write_files(output / "plugins" / provider, files)
        archive = output / f"prisma-skills-{provider}-{VERSION}.zip"
        write_zip(archive, files)
        archives.append(archive)
    (output / "SHA256SUMS").write_text("".join(
        f"{sha256(path.read_bytes()).hexdigest()}  {path.name}\n" for path in archives
    ), encoding="ascii", newline="\n")


def main():
    parser = ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--sync", action="store_true", help="Actualiza los recursos generados del repositorio.")
    mode.add_argument("--check", action="store_true", help="Comprueba los recursos generados del repositorio.")
    parser.add_argument("--output", type=Path, default=ROOT / "dist/marketplaces")
    args = parser.parse_args()
    skills, config = read_candidate()
    if args.sync or args.check:
        sync(skills, config, check=args.check)
    else:
        build(args.output, skills, config)


if __name__ == "__main__":
    main()
