"""Reproduce Ciencias C01 y sus variaciones con los archivos del repositorio."""
from decimal import Decimal
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from core.prisma_core.cases import assessment
from core.prisma_core.maths import calculate
from core.prisma_core.reporting import report
from core.prisma_core.scenarios import explore


def fixture(name):
    path = ROOT / "tests/fixtures" / f"{name}.json"
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    case = fixture("ciencias-c01")
    result = assessment(case)
    profile = result["profile"]
    improvement = calculate(
        {key: row["answer"] for key, row in case["criteria"].items()}
        | {"X.1": "yes", "M.1": "yes", "A.PESO.3": "yes"}
    )
    scenarios = explore(fixture("ciencias-c01-pendiente"), fixture("ciencias-c01-escenarios"))
    if (ROOT / "docs/demo/ciencias-c01.md").read_text(encoding="utf-8") != report(case):
        raise ValueError("El informe de documentación requiere regeneración.")
    scores = [profile["Q0"], profile["Q"], improvement["Q"],
              scenarios["minimum"]["Q"], scenarios["maximum"]["Q"]]
    expected = ["6.84", "6.00", "7.45", "3.00", "8.08"]
    if [value.quantize(Decimal("0.01")) for value in scores] != list(map(Decimal, expected)):
        raise ValueError("La demostración difiere del Anexo C.")
    print(f"C01: {result['state']} · Seguridad {result['safety']}")
    labels = ("PRISMA Q0", "PRISMAX Q", "Mejora C.2", "Mínimo C.3", "Máximo C.3")
    for label, value in zip(labels, scores, strict=True):
        print(f"{label} · {value} ({value:.2f})")
    print("Informe verificado: docs/demo/ciencias-c01.md")


if __name__ == "__main__":
    main()
