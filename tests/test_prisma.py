from copy import deepcopy
from decimal import Decimal
import json
from pathlib import Path
import unittest

from core.prisma_core.cases import assessment
from core.prisma_core.cli import unique_object
from core.prisma_core.maths import calculate, category, CRITERIA, GROUPS
from core.prisma_core.panel import aggregate
from core.prisma_core.reporting import compare, report
from core.prisma_core.scenarios import explore

FIXTURES = Path(__file__).parent / "fixtures"


def fixture(name):
    return json.loads((FIXTURES / (name + ".json")).read_text(encoding="utf-8"))


def c01():
    return fixture("ciencias-c01")


def base_answers():
    return {key: row["answer"] for key, row in c01()["criteria"].items()}


class MathTests(unittest.TestCase):
    def test_rubric_rows_and_weights(self):
        self.assertEqual(len(CRITERIA), 35)
        self.assertEqual([key for key, row in CRITERIA.items() if row["critical"]],
                         ["P.1", "R.2", "I.1", "M.1", "X.1", "X.2"])
        for group in GROUPS:
            rows = [row for row in CRITERIA.values() if row["group"] == group]
            self.assertEqual(sum(Decimal(row["weight"]) for row in rows), 10)
            self.assertTrue(all(row["question"] and len(row["anchors"]) == 3 for row in rows))

    def test_c01(self):
        result = assessment(c01())
        self.assertEqual((result["state"], result["safety"]), ("emittable", "continue_with_conditions"))
        score = result["profile"]
        expected = {"P": "9", "R": "10", "I": "10", "M": "5", "G": "5.5", "O": "5.5",
                    "D": "5.5", "B": "5.5", "H": "5.5", "s": "5.5", "S": "4.5", "A": "5.5",
                    "X": "8.25", "capX": "6", "Q": "6"}
        for key, value in expected.items():
            self.assertEqual(score[key], Decimal(value), key)
        self.assertEqual(f"{score['Q0']:.2f}", "6.84")
        self.assertEqual(score["category"], "Producto viable")

    def test_c02(self):
        score = calculate(base_answers() | dict.fromkeys(("X.1", "M.1", "A.PESO.3"), "yes"))
        self.assertEqual((f"{score['Q']:.2f}", score["category"]), ("7.45", "Institucionalizar"))

    def test_c03(self):
        case = fixture("ciencias-c01-pendiente")
        plan = fixture("ciencias-c01-escenarios")
        result = explore(case, plan)
        self.assertEqual(result["count"], 27)
        self.assertEqual(f"{result['minimum']['Q']:.2f}", "3.00")
        self.assertEqual(f"{result['maximum']['Q']:.2f}", "8.08")
        self.assertEqual(set(result["categories"]), {"Por debajo del umbral", "Prueba de concepto", "Producto viable"})
        self.assertTrue(all(row["M"] == 5 for row in result["scenarios"]))
        self.assertNotIn("profile", assessment(case))
        restricted = explore(case, plan | {"exclude": [{"P.2": "yes", "S.G.1": "no"}]})
        self.assertEqual(restricted["count"], 24)
        self.assertLess(restricted["maximum"]["Q"], result["maximum"]["Q"])

    def test_c04(self):
        base = base_answers()
        self.assertEqual(calculate(base | {"X.1": "no"})["X"], Decimal("6.50"))
        self.assertEqual(calculate(base | {"X.1": "no"})["Q"], 3)
        score = calculate(base | {"X.1": "yes", "X.2": "yes", "X.3": "no"})
        self.assertEqual((score["X"], f"{score['Q']:.2f}", score["x_barriers"]), (8, "6.84", ["X.3"]))
        safety = [key for key in base if key.startswith("S.")]
        self.assertEqual(calculate(base | dict.fromkeys(safety, "no"))["S"], 9)
        self.assertEqual(calculate(base | dict.fromkeys(safety, "yes"))["Q"], 0)
        score = calculate(base | {"P.1": "no"})
        self.assertEqual((score["P"], f"{score['Q']:.2f}", score["category"]), (3, "4.74", "Prueba de concepto"))
        self.assertEqual(calculate(base | {key: "no" for key in base if key.startswith("P.")})["base"], 0)
        ideal = {key: "no" if key in safety else "yes" for key in base}
        for key in ("P.1", "R.2", "I.1"):
            self.assertEqual(f"{calculate(ideal | {key: 'no'})['Q']:.2f}", "9.15")
        self.assertEqual(calculate(ideal | {"M.1": "no"})["category"], "Producto viable")
        for key in ("X.1", "X.2"):
            self.assertEqual(calculate(ideal | {key: "partial"})["Q"], 6)
        for key in ("X.3", "X.4"):
            self.assertEqual(calculate(ideal | {key: "no"})["Q"], 10)

    def test_cut_boundaries(self):
        self.assertEqual(category(Decimal("3.9999999999999999999"), 6), "Por debajo del umbral")
        self.assertEqual(category(Decimal("4"), 6), "Prueba de concepto")
        self.assertEqual(category(Decimal("5.9999999999999999999"), 6), "Prueba de concepto")
        self.assertEqual(category(Decimal("6"), 5), "Producto viable")
        self.assertEqual(category(Decimal("6"), 6), "Institucionalizar")
        self.assertEqual(category(Decimal("6.0000000000000000001"), 6), "Institucionalizar")

    def test_monotonicity_and_caps(self):
        base = base_answers()
        for key, row in CRITERIA.items():
            low, mid, high = (calculate(base | {key: answer})["Q0"] for answer in ("no", "partial", "yes"))
            if row["polarity"] == "risk":
                self.assertGreaterEqual(low, mid)
                self.assertGreaterEqual(mid, high)
            else:
                self.assertLessEqual(low, mid)
                self.assertLessEqual(mid, high)


class ClosureTests(unittest.TestCase):
    def test_pending_and_duplicate(self):
        for update in ({"source_ids": []}, {"disagreement_open": True}, {"status": "proposed"}):
            case = c01()
            case["criteria"]["I.1"].update(update)
            self.assertNotIn("profile", assessment(case))
        case = c01()
        del case["criteria"]["R.1"]
        self.assertEqual(assessment(case)["confirmed"], 34)
        with self.assertRaises(ValueError):
            unique_object([("P.1", 0), ("P.1", 1)])

    def test_stop_precedes_panel_empty_and_high_score(self):
        case = fixture("alto-impacto")
        case["criteria"].clear()
        stop = dict(outcome="stop", scope="Evaluación individual", reason="Orden humana registrada",
                    reviewer="colega", case_version="1")
        case["safety_review"] = stop
        result = assessment(case)
        self.assertEqual((result["state"], result["safety"]), ("requires_panel", "stop"))
        self.assertNotIn("profile", result)
        case = c01()
        case["safety_review"] = stop
        self.assertEqual(assessment(case)["state"], "internal")
        self.assertNotIn("profile", assessment(case))
        self.assertIn("profile", assessment(case, include_internal=True))
        self.assertNotIn("6.84", report(case))
        self.assertIn("No habilitar", report(case))

    def test_scope_or_safety_pending(self):
        case = c01()
        case["scope"]["student_effect"] = False
        self.assertEqual(assessment(case)["state"], "not_covered")
        case = c01()
        case["safety_review"]["reviewer"] = "desconocida"
        self.assertEqual(assessment(case)["state"], "internal")
        case = c01()
        case["criteria"].pop("P.1")
        self.assertEqual(assessment(case)["safety"], "continue_with_conditions")
        self.assertNotIn("profile", assessment(case))

    def test_comparison_guards(self):
        case = c01()
        self.assertEqual(compare(case, deepcopy(case), "Mismo expediente")["criteria"], [])
        with self.assertRaises(ValueError):
            compare(case, case, "Mismo expediente", public=True)
        with self.assertRaises(ValueError):
            compare(case, fixture("ciencias-c01-pendiente"), "Evidencia incompleta")

    def test_large_scenario_space(self):
        case = c01()
        options = {key: ["no", "partial", "yes"] for key in list(CRITERIA)[:10]}
        for key in options:
            del case["criteria"][key]
        result = explore(case, {"options": options, "hypothesis": "Opciones independientes"})
        self.assertEqual(result["method"], "monotonic_bounds")
        self.assertNotIn("categories", result)


def panel_votes(answers):
    case = c01()
    people = ["a", "b", "c", "d"][:len(answers)]
    for person in people + ["judge"]:
        case["participants"][person] = {"kind": "human", "relationship": "Revisión externa",
                                        "conflicts": "Sin conflictos declarados", "independent": True}
    record = {"round_id": "r1", "votes": [
        {"voter": person, "answer": answer, "rationale": "Fundamento registrado",
         "source_ids": ["P.1"], "case_version": "1", "round_id": "r1"}
        for person, answer in zip(people, answers)
    ], "closure": {"case_version": "1", "round_id": "r1",
                   "dispositions": dict.fromkeys(people, "accept")}}
    return case, record


class PanelTests(unittest.TestCase):
    def check_panel(self, key, answers):
        case, record = panel_votes(answers)
        return aggregate(key, record, case, {"P.1"})

    def test_median_and_fourth(self):
        self.assertEqual(self.check_panel("P.1", ["yes"]*3)["answer"], "yes")
        votes = ["yes", "yes", "partial"]
        self.assertEqual(self.check_panel("P.2", votes)["answer"], "yes")
        self.assertTrue(self.check_panel("P.1", votes)["fourth_required"])
        self.assertTrue(self.check_panel("P.2", ["yes", "partial", "no"])["fourth_required"])
        self.assertIsNone(self.check_panel("P.2", ["yes", "partial"])["answer"])
        four = ["no", "partial", "yes", "no"]
        self.assertEqual(self.check_panel("P.1", four)["answer"], "no")
        self.assertEqual(self.check_panel("S.G.1", four)["answer"], "partial")

    def test_c05(self):
        grades = (("yes", "yes", "yes"), ("yes", "no", "no"),
                  ("no", "yes", "no"), ("no", "no", "yes"))
        medians = {f"P.{i}": self.check_panel(f"P.{i}", col)["answer"]
                   for i, col in enumerate(grades, 1)}
        self.assertEqual(calculate(base_answers() | medians)["P"], Decimal("3.50"))

    def test_objection_adjudication_and_revision(self):
        case, record = panel_votes(["no", "partial", "yes", "no"])
        record["closure"]["dispositions"]["a"] = {"objection": "Discrepancia documentada"}
        self.assertIsNone(aggregate("P.1", record, case, {"P.1"})["answer"])
        record["closure"]["adjudication"] = {"reviewer": "judge", "competence": "Revisión pedagógica",
                                              "rationale": "Según las pruebas", "answer": "yes",
                                              "source_ids": ["P.1"]}
        self.assertEqual(aggregate("P.1", record, case, {"P.1"})["status"], "adjudicated")
        self.assertIsNone(aggregate("P.1", record, case | {"case_version": "2"}, {"P.1"})["answer"])

    def test_models_cannot_close_human_panel(self):
        case, record = panel_votes(["yes"]*3)
        case["evaluation"]["performed"] = "model_panel"
        case["scope"]["high_impact"] = True
        for person in ("a", "b", "c"):
            case["participants"][person].update(kind="model", provider="Ejemplo", model="M", session_id=person)
        self.assertEqual(aggregate("P.1", record, case, {"P.1"}, humans=False)["status"], "pending")
        self.assertEqual(assessment(case)["state"], "requires_panel")
