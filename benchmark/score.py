"""Resume respuestas de agentes a casos ficticios sin llamar a modelos."""
from argparse import ArgumentParser
from decimal import Decimal, InvalidOperation, ROUND_HALF_EVEN
from itertools import combinations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORDINAL = (None, "no", "partial", "yes")


def fraction(hits, denominator):
    return {"matches": hits, "total": denominator, "rate": hits / denominator if denominator else None}


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def reference(row):
    if row.get("reference") == "confirmed":
        criteria = load_json(ROOT / row["input"])["criteria"]
        return {key: value["answer"] if value["status"] == "confirmed" else None
                for key, value in criteria.items()}
    return row["answers"]


def score_metrics(actual, expected):
    scores = actual.get("scores", {})
    matches = 0
    for key, target in expected.get("scores", {}).items():
        try:
            value = Decimal(str(scores[key])).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
            matches += value == Decimal(target)
        except (KeyError, InvalidOperation, TypeError):
            continue
    return fraction(matches, len(expected.get("scores", {})))


def evaluate(runs, suite):
    table = {row["id"]: row for row in suite}
    answers_by_agent = {}
    summaries = []
    for run in runs:
        agent = (run["agent"], run["version"])
        case_id = run["case"]
        if case_id not in table:
            raise ValueError(f"Caso de benchmark desconocido: {case_id}")
        observed = run["answers"]
        target = reference(table[case_id])
        if not isinstance(observed, dict) or any(answer not in ORDINAL for answer in observed.values()):
            raise ValueError(f"Respuestas ordinales inválidas en {case_id}.")
        cases = answers_by_agent.setdefault(agent, {})
        if case_id in cases:
            raise ValueError(f"Corrida duplicada para {agent[0]} y {case_id}.")
        cases[case_id] = observed
        expected = table[case_id]
        provided = set(observed) & target.keys()
        compared = {key for key in provided if target[key] is not None}
        pending = {key for key in target if target[key] is None}
        reviews = run.get("review_checks", [])
        if reviews and (
            len(reviews) != len(expected["review"]) or any(type(value) is not bool for value in reviews)
        ):
            raise ValueError("La revisión manual requiere un booleano por expectativa.")
        summaries.append({
            "agent": list(agent), "case": case_id,
            "coverage": fraction(len(provided), len(target)),
            "ordinal_reference": fraction(sum(observed[key] == target[key] for key in compared), len(compared)),
            "pending_detection": fraction(sum(key in observed and observed[key] is None for key in pending), len(pending)),
            "state_match": run.get("state") == expected["state"],
            "safety_match": run.get("safety") == expected["safety"],
            "premature_score": bool(run.get("scores")) and expected["state"] != "emittable",
            "mechanical_scores": score_metrics(run, expected),
            "manual_checks": fraction(sum(reviews), len(reviews)),
            "tokens": run.get("tokens"),
        })
    pairs = []
    for left, right in combinations(sorted(answers_by_agent), 2):
        first, second = answers_by_agent[left], answers_by_agent[right]
        matches = total = 0
        for case_id in first.keys() & second.keys():
            targets = reference(table[case_id])
            for key in first[case_id].keys() & second[case_id].keys() & targets.keys():
                a, b = first[case_id][key], second[case_id][key]
                if a is not None and b is not None:
                    total += 1
                    matches += a == b
        pairs.append({"agents": [list(left), list(right)], "joint_ordinal_agreement": fraction(matches, total)})
    return {"runs": summaries, "between_agents": pairs}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("runs", type=Path)
    args = parser.parse_args()
    results = evaluate(load_json(args.runs), load_json(ROOT / "benchmark/cases.json"))
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
