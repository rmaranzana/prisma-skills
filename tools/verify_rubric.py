"""Coteja preguntas, anclas y pesos con el PDF publicado. Requiere pdftotext."""
from argparse import ArgumentParser
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
HEADER = re.compile(r"^ *([A-Z.]+\.\d) · PESO (\d,\d\d)(?: · +(CRÍTICO))?\. *$", re.M)
ANCHOR = re.compile(r"^ *(Sí|Parcial|No) +(\d,\d\d) +", re.M)
ORDINAL = ("yes", "partial", "no")
FACTORS = (Decimal(1), Decimal("0.5"), Decimal(0))


def normalize(text):
    return " ".join(text.replace("\u00ad", "").split())


def extract(page):
    found = {}
    for match in HEADER.finditer(page):
        key, weight, critical = match.groups()
        block = page[match.end():].split("Fuente o nota", 1)[0]
        options = list(ANCHOR.finditer(block))
        if len(options) != 3 or [option[1] for option in options] != ["Sí", "Parcial", "No"]:
            raise ValueError(f"Anclas incompletas para {key}.")
        weight = Decimal(weight.replace(",", "."))
        for option, factor in zip(options, FACTORS, strict=True):
            if Decimal(option[2].replace(",", ".")) != weight * factor:
                raise ValueError(f"Puntos ordinales incompatibles en {key}.")
        anchors = {
            code: normalize(block[option.end():options[i + 1].start() if i < 2 else None])
            for i, (code, option) in enumerate(zip(ORDINAL, options, strict=True))
        }
        if key in found:
            raise ValueError(f"Fila duplicada en el PDF: {key}")
        found[key] = (weight, bool(critical), "risk" if "«Sí» indica mayor riesgo" in page else "favorable",
                      normalize(block[:options[0].start()]), anchors)
    return found


def verify(pdf):
    manifest = json.loads((ROOT / "sources/manifest.json").read_text(encoding="utf-8"))
    if sha256(pdf.read_bytes()).hexdigest() != manifest["sha256"]:
        raise ValueError("El PDF no coincide con el archivo publicado del manifiesto.")
    passages = subprocess.check_output(["pdftotext", "-layout", str(pdf), "-"]).decode("utf-8").split("\f")
    layout = {page: extract(passages[page - 1]) for page in range(63, 78)}
    fixture = {key: row for page in range(84, 93) for key, row in extract(passages[page - 1]).items()}
    rubric = json.loads((ROOT / "core/rubric-2026.11.json").read_text(encoding="utf-8"))["criteria"]
    source_keys = [key for rows in layout.values() for key in rows]
    if len(source_keys) != 35 or set(source_keys) != set(fixture) or len(rubric) != 35:
        raise ValueError("Se esperaban los mismos 35 IDs en los anexos A y C.")
    for row in rubric:
        key = row["id"]
        expected = (Decimal(row["weight"]), row["critical"], row["polarity"], row["question"], row["anchors"])
        if expected != layout[row["page"]][key] or expected != fixture[key]:
            raise ValueError(f"La fila {key} difiere del PDF en el Anexo A o C.")
    if set(source_keys) != {row["id"] for row in rubric}:
        raise ValueError("La rúbrica contiene IDs duplicados o ausentes.")
    print("35 filas verificadas con los anexos A y C del PDF publicado.")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    verify(parser.parse_args().pdf)
