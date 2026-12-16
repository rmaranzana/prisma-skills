"""Validación del expediente, cierre y compuerta de emisión."""
from datetime import date
import re

from . import __version__
from .maths import CALIBRATION, CRITERIA, FACTORS, RUBRIC, calculate
from .panel import aggregate, documented, independent

MODES = ("self", "accompanied", "human_panel", "model_panel")
PURPOSES = ("internal", "external_formal", "public_cross_institution")
COMPATIBLE_SOFTWARE = {"0.1.0", __version__}
SAFETY = ("stop", "disagreement", "pending", "continue_with_conditions", "continue")
VERSIONS = {"schema": "1.0", "protocol": "1.0", "rubric": RUBRIC["version"],
            "calibration": CALIBRATION["id"], "software": __version__}
SCOPE_FIELDS = ("task", "audience", "context", "period", "tools", "processed_data",
                "decisions", "exclusions")


def validate(case):
    if not isinstance(case, dict):
        raise ValueError("Se esperaba un objeto JSON para el expediente.")
    if not documented(case, ("case_id", "case_version", "date")):
        raise ValueError("Completar case_id, case_version y date.")
    try:
        if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", case["date"]):
            raise ValueError
        date.fromisoformat(case["date"])
    except ValueError as exc:
        raise ValueError("Completar date con formato AAAA-MM-DD.") from exc
    versions = case.get("versions")
    if not isinstance(versions, dict) or any(
        versions.get(key) != value for key, value in VERSIONS.items() if key != "software"
    ):
        raise ValueError("Versiones metodológicas o de expediente incompatibles.")
    software = versions.get("software")
    if not isinstance(software, str) or software not in COMPATIBLE_SOFTWARE:
        raise ValueError("Versión de software del expediente incompatible.")
    if case.get("language") not in ("es", "en"):
        raise ValueError("language debe ser es o en.")
    for field in ("scope", "sources", "participants", "criteria", "evaluation", "safety_review"):
        if not isinstance(case.get(field), dict):
            raise ValueError(f"{field} debe ser un objeto.")
    if case.get("purpose") not in PURPOSES:
        raise ValueError("Propósito desconocido.")
    scope = case["scope"]
    if scope.get("student_effect") is not None and type(scope["student_effect"]) is not bool:
        raise ValueError("scope.student_effect debe ser booleano o null.")
    if scope.get("high_impact") is not None and type(scope["high_impact"]) is not bool:
        raise ValueError("scope.high_impact debe ser booleano o null.")
    if case["evaluation"].get("performed") not in (*MODES, None):
        raise ValueError("Modalidad realizada desconocida.")
    if case["evaluation"].get("requested") not in (*MODES, None):
        raise ValueError("Modalidad requerida desconocida.")
    evaluation = case["evaluation"]
    check_optional(evaluation, {"primary": str, "accompanied_review": dict}, "evaluation")
    check_optional(evaluation.get("accompanied_review") or {}, {
        "reviewer": str, "case_version": str, "safety_reviewed": bool,
        "safety_disagreement_open": bool,
    }, "evaluation.accompanied_review")
    for key, source in case["sources"].items():
        if not key or not documented(source, ("kind", "reference", "location", "date", "access")):
            raise ValueError(f"Referencia incompleta en sources.{key}.")
    for key, person in case["participants"].items():
        if not key or not documented(person, ("relationship", "conflicts")):
            raise ValueError(f"Documentar vínculo y conflictos en participants.{key}.")
        if person.get("kind") not in ("human", "model"):
            raise ValueError(f"Tipo de participante desconocido en participants.{key}.")
    for key, row in case["criteria"].items():
        if key not in CRITERIA or not isinstance(row, dict):
            raise ValueError(f"Criterio desconocido o inválido: {key}.")
        if {"weight", "polarity", "critical", "anchors"} & row.keys():
            raise ValueError(f"Parámetros normativos externos en {key}.")
        if row.get("answer") not in (None, *FACTORS) or row.get("status") not in (
            "proposed", "confirmed", "pending"
        ):
            raise ValueError(f"Respuesta o estado desconocido en {key}.")
        check_source_ids(row, case["sources"], key)
        check_optional(row, {
            "anchor": str, "confirmed_by": str, "reviewed_by": str, "case_version": str,
            "rationale": str, "review_notes": str, "disagreement_open": bool,
        }, key)
        if "panel" in row and not isinstance(row["panel"], dict):
            raise ValueError(f"panel debe ser un objeto en {key}.")
        if row.get("status") == "confirmed" and row.get("answer") is None:
            raise ValueError(f"Una confirmación requiere respuesta ordinal en {key}.")
    safety = case["safety_review"]
    if safety.get("outcome", "pending") not in SAFETY:
        raise ValueError("Salida de Seguridad desconocida.")
    check_optional(safety, {"reviewer": str, "case_version": str, "reason": str,
                            "scope": str, "scenarios": list, "conditions": list}, "safety_review")
    for section in ("scenarios", "conditions"):
        for index, row in enumerate(safety.get(section) or []):
            field = f"safety_review.{section}[{index}]"
            if not isinstance(row, dict):
                raise ValueError(f"{field} debe ser un objeto.")
            check_source_ids(row, case["sources"], field)
            check_optional(row, {"objection_open": bool}, field)
    decision = case.get("institutional_decision")
    if decision is not None and not documented(decision, ("authority", "decision", "next_steps",
                                                          "responsible", "deadline", "proof")):
        raise ValueError("La decisión institucional registrada requiere autoridad, medidas y prueba.")
    return case


def check_optional(record, fields, location):
    for field, expected in fields.items():
        if record.get(field) is not None and type(record[field]) is not expected:
            raise ValueError(f"Formato inválido en {location}.{field}.")
    for field in ("scenarios", "conditions"):
        if field in fields and field in record and record[field] is None:
            raise ValueError(f"{location}.{field} debe ser una lista.")


def check_source_ids(record, sources, location):
    references = record.get("source_ids", [])
    if not isinstance(references, list) or any(not isinstance(ref, str) for ref in references):
        raise ValueError(f"source_ids debe ser una lista de IDs en {location}.")
    if len(set(references)) != len(references) or not set(references) <= sources.keys():
        raise ValueError(f"Referencias duplicadas o desconocidas en {location}.")


def human(case, key):
    person = case["participants"].get(key, {})
    return person if person.get("kind") == "human" else {}


def reviewed_safety(case):
    review = case["safety_review"]
    outcome = review.get("outcome", "pending")
    reviewer = human(case, review.get("reviewer"))
    if not reviewer or review.get("case_version") != case["case_version"]:
        return "pending"
    # La orden humana documentada prevalece incluso si faltan escenarios.
    if outcome == "stop" and documented(review, ("scope", "reason")):
        return "stop"
    scenarios = review.get("scenarios", [])
    if not isinstance(scenarios, list) or any(not isinstance(item, dict) for item in scenarios):
        return "pending"
    if documented(review, ("scope",)) and any(
        item.get("conclusion") == "stop" and documented(item, ("reason",)) for item in scenarios
    ):
        return "stop"
    if outcome == "disagreement" or any(item.get("objection_open") for item in scenarios):
        return "disagreement"
    if not scenarios or not documented(review, ("scope",)):
        return "pending"
    for item in scenarios:
        if not documented(item, ("failure", "harm", "affected", "detection", "containment",
                                 "tested_controls", "conclusion")):
            return "pending"
        refs = item.get("source_ids")
        if not isinstance(refs, list) or not refs or not set(refs) <= case["sources"].keys():
            return "pending"
        if item["conclusion"] not in ("continue", "continue_with_conditions"):
            return "pending"
    if outcome == "continue_with_conditions":
        conditions = review.get("conditions")
        if not isinstance(conditions, list) or not conditions or not all(
            documented(item, ("measure", "responsible", "deadline", "verification"))
            and item.get("when") in ("prior", "follow_up") for item in conditions
        ):
            return "pending"
        return outcome
    if outcome == "continue" and all(item["conclusion"] == "continue" for item in scenarios):
        return outcome
    return "pending"


def assessment(case, include_internal=False, *, include_profile=True):
    validate(case)
    evaluation, scope = case["evaluation"], case["scope"]
    rows, sources = case["criteria"], set(case["sources"])
    version = case["case_version"]
    performed = evaluation.get("performed")
    safety = reviewed_safety(case)
    accompanied = evaluation.get("accompanied_review") or {}
    severe_conflict = any(row.get("disagreement_open") and CRITERIA[key]["critical"]
                          for key, row in rows.items())
    must_panel = (
        case["purpose"] != "internal" or scope.get("high_impact") is True
        or evaluation.get("requested") == "human_panel"
        or (performed == "accompanied" and (severe_conflict or safety == "disagreement"))
    )
    required = "human_panel" if must_panel else evaluation.get("requested") or "self"
    if required == "model_panel":
        required = "self"
    primary = evaluation.get("primary")
    second = accompanied.get("reviewer")
    accompaniment = (
        second != primary and independent(human(case, second))
        and accompanied.get("case_version") == version
        and accompanied.get("safety_reviewed") is True
        and accompanied.get("safety_disagreement_open") is not True
    )
    if performed == "accompanied" and accompanied.get("safety_disagreement_open") is True:
        required = "human_panel"
    ranks = {"self": 1, "accompanied": 2, "human_panel": 3}
    modality = ranks.get(performed, 0) >= ranks[required]
    if performed in ("self", "accompanied"):
        modality = modality and bool(human(case, primary))
    if performed == "accompanied":
        modality = modality and accompaniment

    answers, panel, pending = {}, {}, {}
    for key in CRITERIA:
        row = rows.get(key, {})
        answer = row.get("answer")
        if performed in ("human_panel", "model_panel") and row.get("panel"):
            panel[key] = aggregate(key, row["panel"], case, sources, performed == "human_panel")
        if not (
            row.get("status") == "confirmed" and answer in FACTORS
            and row.get("anchor") == answer and row.get("source_ids")
            and row.get("case_version") == version and documented(row, ("rationale",))
            and not row.get("disagreement_open")
        ):
            pending[key] = "Fundamentar y confirmar el juicio con evidencia vigente."
        elif performed == "human_panel" and panel.get(key, {}).get("answer") != answer:
            pending[key] = "Completar el cierre del panel con este juicio."
        elif performed == "accompanied" and (
            not independent(human(case, second)) or row.get("reviewed_by") != second
            or not documented(row, ("review_notes",))
        ):
            pending[key] = "Completar la segunda revisión de este criterio."
        elif performed in ("self", "accompanied") and (not human(case, primary) or row.get("confirmed_by") != primary):
            pending[key] = "Registrar la confirmación de la persona evaluadora."
        else:
            answers[key] = answer

    if performed in ("human_panel", "accompanied") and pending:
        modality = False

    covered = scope.get("student_effect") is True and scope.get("high_impact") is not None
    covered = covered and documented(scope, SCOPE_FIELDS)
    group_progress = {}
    for key, criterion in CRITERIA.items():
        progress = group_progress.setdefault(criterion["group"], {"confirmed": 0, "pending": 0})
        progress["confirmed" if key in answers else "pending"] += 1
    safety_record = case["safety_review"] if safety != "pending" else None
    if safety_record and safety == "stop":
        safety_record = safety_record | {"reason": safety_record.get("reason") or " · ".join(
            scenario["reason"] for scenario in safety_record.get("scenarios", [])
            if scenario.get("conclusion") == "stop" and scenario.get("reason")
        )}
    result = {
        "case_id": case["case_id"], "case_version": version, "versions": VERSIONS,
        "required_mode": required, "performed_mode": performed, "mode_closed": bool(modality),
        "primary_relationship": human(case, primary).get("relationship"),
        "confirmed": len(answers), "total": len(CRITERIA), "pending": pending, "safety": safety,
        "safety_review": safety_record,
        "institutional_decision": case.get("institutional_decision"), "scope_documented": covered,
        "rubric_verified": RUBRIC["verified"], "panel": panel,
    }
    if scope.get("student_effect") is False:
        state = "not_covered"
    elif required == "human_panel" and (not modality or pending):
        state = "requires_panel"
    elif not covered or not modality or pending:
        state = "pending"
    elif not RUBRIC["verified"] or safety not in ("continue", "continue_with_conditions"):
        state = "internal"
    else:
        state = "emittable"
    result["state"] = state
    result["group_progress"] = group_progress
    if include_profile and (state == "emittable" or (state == "internal" and include_internal)):
        result["profile"] = calculate(answers)
    return result
