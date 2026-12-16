"""Cálculo del perfil de referencia a partir de respuestas cerradas."""
from decimal import Context, Decimal, localcontext
import json
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent
if not (DATA / "rubric-2026.11.json").is_file():
    DATA = DATA.parent / "assets"
RUBRIC = json.loads((DATA / "rubric-2026.11.json").read_text(encoding="utf-8"))
CALIBRATION = json.loads((DATA / "calibration-1.0-R3.json").read_text(encoding="utf-8"))
CRITERIA = {row["id"]: row for row in RUBRIC["criteria"]}
FACTORS = {answer: Decimal(value) for answer, value in CALIBRATION["factors"].items()}
CAPS = {answer: Decimal(value) for answer, value in CALIBRATION["caps"].items()}
GROUPS = ("P", "R", "I", "M", "S.G", "S.O", "S.D", "A.RESPALDO", "A.PESO", "X")
THRESHOLDS = CALIBRATION["thresholds"]


def cube_root(value):
    # Las sumas son múltiplos de 0,25. Reconocer cubos exactos de la
    # misma malla evita error en cortes con medias geométricas exactas.
    if not value:
        return Decimal(0)
    estimate = value ** (Decimal(1) / 3)
    quarter = (estimate * 4).to_integral_value() / 4
    return quarter if quarter ** 3 == value else estimate


def category(q, maturity):
    if q < THRESHOLDS["concept"]:
        return "Por debajo del umbral"
    if q < THRESHOLDS["viable"]:
        return "Prueba de concepto"
    if maturity < THRESHOLDS["maturity"]:
        return "Producto viable"
    return "Institucionalizar"


def calculate(answers):
    if set(answers) != set(CRITERIA) or any(not isinstance(answer, str) or answer not in FACTORS for answer in answers.values()):
        raise ValueError("El cálculo requiere las 35 respuestas ordinales.")
    with localcontext(Context(prec=80)):
        sums = dict.fromkeys(GROUPS, Decimal(0))
        critical = {}
        for key, row in CRITERIA.items():
            answer = answers[key]
            sums[row["group"]] += Decimal(row["weight"]) * FACTORS[answer]
            if row["critical"]:
                critical[key] = CAPS[answer]
        p = min(sums["P"], critical["P.1"])
        r = min(sums["R"], critical["R.2"])
        i = min(sums["I"], critical["I.1"])
        m = min(sums["M"], critical["M.1"])
        scale = Decimal(CALIBRATION["lambda"])
        g, o, d, b, h = (1 + scale * sums[group] for group in GROUPS[4:9])
        s_squared = (g * g * o * d).sqrt()
        s = s_squared.sqrt()
        a = (b * h).sqrt()
        base = cube_root(p * r * i)
        exponent = CALIBRATION["k"]
        fs = 1 - (s_squared / 100 if exponent == 2 else (s / 10) ** exponent)
        fm = 1 + Decimal(CALIBRATION["alpha"]) * (m - 5) / 5
        fa = 1 + Decimal(CALIBRATION["beta"]) * (a - 5) / 5
        q0 = max(Decimal(0), min(Decimal(10), base * fs * fm * fa))
        cap_x = min(critical["X.1"], critical["X.2"])
        q = min(q0, cap_x)
        return {
            "P": p, "R": r, "I": i, "M": m, "S": 10 - s, "A": a,
            "G": g, "O": o, "D": d, "B": b, "H": h, "s": s, "base": base,
            "fs": fs, "fM": fm, "fA": fa, "Q0": q0, "X": sums["X"],
            "capX": cap_x, "Q": q, "category": category(q, m),
            "subtotals": sums, "critical_caps": critical,
            "alerts": [key for key, cap in critical.items() if cap < 10],
            "x_barriers": [key for key in ("X.3", "X.4") if answers[key] != "yes"],
        }
