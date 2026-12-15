"""Interfaz CLI sin dependencias ni acceso de red."""
import argparse
from decimal import Decimal
import json
from pathlib import Path
import sys

from . import __version__
from .cases import assessment, validate
from .maths import CRITERIA
from .panel import aggregate
from .reporting import audit, compare, comparison_map, csv_text, report
from .scenarios import explore


def unique_object(pairs):
    output = {}
    for key, value in pairs:
        if key in output:
            raise ValueError("El JSON contiene una clave duplicada.")
        output[key] = value
    return output


def reject_constant(value):
    raise ValueError("El JSON contiene un valor numérico no admitido.")


def load(path):
    with path.open("rb") as stream:
        data = stream.read(8 * 1024 * 1024 + 1)
    if len(data) > 8 * 1024 * 1024:
        raise ValueError("El JSON supera el límite de 8 MiB.")
    try:
        return json.loads(data.decode("utf-8-sig"), object_pairs_hook=unique_object,
                          parse_constant=reject_constant)
    except (UnicodeDecodeError, RecursionError) as exc:
        raise ValueError("Se requiere un JSON UTF-8 de estructura válida.") from exc


def serialize(value):
    if isinstance(value, Decimal):
        return str(value)
    raise TypeError(type(value).__name__)


def execute(args):
    command = args.command
    if command == "rubric":
        rows = [{**row, **row["anchors"]} for row in CRITERIA.values()]
        if args.csv:
            return csv_text(rows, ("id", "group", "weight", "critical", "polarity", "page",
                                   "question", "yes", "partial", "no"))
        return rows
    case = load(args.input)
    if command == "validate":
        validate(case)
        return {"valid": True}
    if command in ("status", "calculate"):
        return assessment(case, getattr(args, "diagnostic_internal", False),
                          include_profile=command == "calculate")
    if command == "report":
        return report(case, args.diagnostic_internal)
    if command == "audit":
        return audit(case)
    if command == "panel":
        validate(case)
        humans = case["evaluation"].get("performed") == "human_panel"
        if case["evaluation"].get("performed") not in ("human_panel", "model_panel"):
            raise ValueError("Indicar modalidad de panel.")
        return {key: aggregate(key, row.get("panel", {}), case, set(case["sources"]), humans)
                for key, row in case["criteria"].items()}
    if command == "scenarios":
        result = explore(case, load(args.plan))
        if args.csv:
            rows = result.get("scenarios", [])
            if not rows:
                raise ValueError("La exportación CSV requiere enumeración exacta.")
            return csv_text([{**row, "assignment": json.dumps(row["assignment"])} for row in rows],
                            ("Q", "M", "category", "assignment"))
        return result
    result = compare(case, load(args.other), args.note, args.public)
    if args.map:
        return comparison_map(result)
    if args.csv:
        return csv_text([{"dimension": key, **values} for key, values in result["dimensions"].items()],
                        ("dimension", "before", "after"))
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version=f"PRISMA Skills {__version__}")
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("validate", "status", "calculate", "report", "panel", "scenarios", "audit", "compare", "rubric"):
        sub = commands.add_parser(name)
        if name != "rubric":
            sub.add_argument("--input", required=True, type=Path)
        sub.add_argument("--output", type=Path)
        if name in ("calculate", "report"):
            sub.add_argument("--diagnostic-internal", action="store_true")
        if name in ("rubric", "scenarios"):
            sub.add_argument("--csv", action="store_true")
        if name == "scenarios":
            sub.add_argument("--plan", required=True, type=Path)
        if name == "compare":
            formats = sub.add_mutually_exclusive_group()
            formats.add_argument("--csv", action="store_true")
            formats.add_argument("--map", action="store_true")
            sub.add_argument("--other", required=True, type=Path)
            sub.add_argument("--note", required=True)
            sub.add_argument("--public", action="store_true")
    args = parser.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    try:
        result = execute(args)
        output = result if isinstance(result, str) else json.dumps(
            result, ensure_ascii=False, indent=2, default=serialize
        ) + "\n"
        if args.output:
            with args.output.open("x", encoding="utf-8", newline="") as stream:
                stream.write(output)
        else:
            sys.stdout.write(output)
    except FileExistsError:
        parser.exit(2, "El archivo de salida ya existe. Elegir otro nombre.\n")
    except (ValueError, TypeError, AttributeError, KeyError, OSError, RecursionError) as exc:
        message = str(exc) if isinstance(exc, ValueError) else "Revisar el formato de los datos o la ruta."
        parser.exit(2, f"PRISMA: {message}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
