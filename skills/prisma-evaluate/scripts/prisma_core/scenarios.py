"""Enumeración acotada de hipótesis explícitas."""
from itertools import product
from math import prod

from .cases import assessment
from .maths import CRITERIA, FACTORS, calculate


def explore(case, plan):
    status = assessment(case, include_profile=False)
    if not status["scope_documented"] or not status["pending"] or status["safety"] == "stop":
        raise ValueError("Los escenarios requieren alcance documentado, pendientes y ausencia de una orden de detener.")
    if not isinstance(plan, dict) or not isinstance(plan.get("options"), dict):
        raise ValueError("Indicar opciones explícitas para cada criterio pendiente.")
    options = plan["options"]
    hypothesis = plan.get("hypothesis")
    if not isinstance(hypothesis, str) or not hypothesis.strip() or set(options) != set(status["pending"]):
        raise ValueError("Explicar la hipótesis e indicar opciones para todos los pendientes.")
    for choices in options.values():
        if (not isinstance(choices, list) or not choices or
            any(not isinstance(choice, str) or choice not in FACTORS for choice in choices) or len(set(choices)) != len(choices)):
            raise ValueError("Opciones inválidas o repetidas.")
    exclusions = plan.get("exclude", [])
    if not isinstance(exclusions, list) or any(
        not isinstance(rule, dict) or not rule or any(
            key not in options or answer not in options[key] for key, answer in rule.items()
        ) for rule in exclusions
    ):
        raise ValueError("Cada exclusión debe describir una combinación de hipótesis.")
    size = prod(map(len, options.values()))
    fixed = {key: row["answer"] for key, row in case["criteria"].items() if key not in options}
    result = {"state": "exploratory", "hypothesis": hypothesis, "options": options,
              "excluded_combinations": exclusions, "coverage": status["confirmed"],
              "total": status["total"], "safety": status["safety"], "space": size}
    if size > 20000:
        result.update(method="not_enumerated", count=0, message="Reducir el espacio (límite 20.000).")
        if not exclusions:
            order = {"no": 0, "partial": 1, "yes": 2}
            for name, favorable in (("maximum", True), ("minimum", False)):
                assignment = {
                    key: sorted(values, key=order.get)[
                        -1 if favorable != (CRITERIA[key]["polarity"] == "risk") else 0
                    ]
                    for key, values in options.items()
                }
                score = calculate(fixed | assignment)
                result[name] = {"Q": score["Q"], "M": score["M"], "assignment": assignment}
            result.update(method="monotonic_bounds", message="Extremos bajo independencia. Categorías sin enumerar.")
        return result
    observed = []
    for values in product(*options.values()):
        assignment = dict(zip(options, values, strict=True))
        if any(all(assignment[key] == answer for key, answer in rule.items()) for rule in exclusions):
            continue
        score = calculate(fixed | assignment)
        observed.append({"Q": score["Q"], "M": score["M"], "category": score["category"],
                         "assignment": assignment})
    if not observed:
        raise ValueError("Las restricciones excluyen todo el espacio.")
    result.update(method="exact", count=len(observed), minimum=min(observed, key=lambda row: row["Q"]),
                  maximum=max(observed, key=lambda row: row["Q"]),
                  categories=sorted({row["category"] for row in observed}), scenarios=observed)
    return result
