"""Consolidación ordinal con cierre humano explícito."""
from .maths import CRITERIA

ORDER = ("no", "partial", "yes")


def documented(item, fields):
    return isinstance(item, dict) and all(
        isinstance(item.get(field), str) and item[field].strip() for field in fields
    )


def known_references(refs, sources):
    return (isinstance(refs, list) and bool(refs)
            and all(isinstance(ref, str) for ref in refs) and set(refs) <= sources)


def independent(person):
    return person.get("independent") is True and documented(person, ("relationship", "conflicts"))


def aggregate(key, record, case, sources, humans=True):
    criterion = CRITERIA[key]
    people = case.get("participants", {})
    version = case["case_version"]
    round_id = record.get("round_id")
    votes = record.get("votes", [])
    result = {"answer": None, "status": "pending", "fourth_required": False}

    def valid_vote(vote):
        if not documented(vote, ("voter", "rationale")):
            return False
        refs = vote.get("source_ids")
        person = people.get(vote["voter"], {})
        eligible = independent(person)
        return (
            vote.get("answer") in ORDER
            and known_references(refs, sources)
            and vote.get("blind") is True
            and vote.get("case_version") == version and vote.get("round_id") == round_id
            and eligible and person.get("kind") == ("human" if humans else "model")
        )

    if not documented(record, ("round_id",)) or not isinstance(votes, list) or len(votes) not in (3, 4):
        return result
    if not all(valid_vote(vote) for vote in votes):
        return result
    voters = {vote["voter"] for vote in votes}
    if len(voters) != len(votes):
        return result
    if not humans:
        models = [people[vote["voter"]] for vote in votes]
        if not all(documented(model, ("provider", "model", "session_id")) for model in models):
            return result
        if len({(model["provider"], model["model"]) for model in models}) != len(models):
            return result
        if len({model["session_id"] for model in models}) != len(models):
            return result
    values = [ORDER.index(vote["answer"]) for vote in votes]
    median = sorted(values[:3])[1]
    matches = values[:3].count(median)
    needs_fourth = matches == 1 or (criterion["critical"] and matches < 3)
    result.update(median=ORDER[median], agreement={"matches": matches, "votes": 3},
                  fourth_required=needs_fourth)
    if len(votes) != 3 + needs_fourth:
        return result
    proposed = median
    if needs_fourth:
        sorted_votes = sorted(values)
        proposed = sorted_votes[2 if criterion["polarity"] == "risk" else 1]
    result["proposed"] = ORDER[proposed]
    if not humans:
        result["status"] = "exploratory"
        return result

    closure = record.get("closure", {})
    if (
        not isinstance(closure, dict) or closure.get("case_version") != version
        or closure.get("round_id") != round_id or closure.get("material_evidence_pending") is True
    ):
        return result
    dispositions = closure.get("dispositions", {})
    if not isinstance(dispositions, dict) or set(dispositions) != voters:
        return result
    if any(
        item != "accept" and not documented(item, ("objection",))
        for item in dispositions.values()
    ):
        return result
    if all(item == "accept" for item in dispositions.values()):
        result.update(answer=ORDER[proposed], status="closed")
        return result
    adjudication = closure.get("adjudication", {})
    if not documented(adjudication, ("reviewer", "rationale", "competence")):
        return result
    reviewer = people.get(adjudication["reviewer"], {})
    refs = adjudication.get("source_ids")
    roster = set(voters)
    for row in case.get("criteria", {}).values():
        other = row.get("panel", {}).get("votes", [])
        if isinstance(other, list):
            roster.update(vote["voter"] for vote in other if documented(vote, ("voter",)))
    if (
        adjudication["reviewer"] not in roster
        and independent(reviewer) and reviewer.get("kind") == "human"
        and adjudication.get("answer") in ORDER
        and known_references(refs, sources)
    ):
        result.update(answer=adjudication["answer"], status="adjudicated",
                      differs_from_median=adjudication["answer"] != ORDER[median])
    return result
