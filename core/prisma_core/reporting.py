"""Informes y comparación con compuerta de emisión compartida."""
import csv
import html
import re
from io import StringIO

from .cases import assessment, SCOPE_FIELDS
from .maths import CRITERIA, category

DOI = "https://doi.org/10.5281/zenodo.24211785"
SAFETY_LABELS = {
    "stop": "No habilitar", "disagreement": "Desacuerdo", "pending": "Pendiente",
    "continue": "Continuar", "continue_with_conditions": "Continuar con condiciones",
}


def safe(value):
    # Los datos de un expediente son texto, incluso si contienen enlaces o Markdown.
    text = html.escape(" ".join(str(value).split()))
    return re.sub(r"[\\`*_~!\[\]()|:@]", lambda match: f"&#{ord(match[0])};", text)


def report(case, include_internal=False):
    result = assessment(case, include_internal)
    lines = [
        f"# PRISMA · {safe(result['case_id'])}", "",
        f"Estado {result['state']} · expediente {safe(case['case_version'])} · {safe(case['date'])}",
        f"Modalidad requerida {result['required_mode']} · realizada {result['performed_mode']}",
        f"Juicios confirmados: {result['confirmed']}/{result['total']}", "",
        f"## Seguridad humana · {SAFETY_LABELS[result['safety']]}", "",
    ]
    review = result["safety_review"]
    if result["primary_relationship"]:
        lines[4:4] = [f"Vínculo de la persona evaluadora · {safe(result['primary_relationship'])}"]
    if review:
        lines.extend(safe(review[field]) for field in ("scope", "reason", "reviewer") if review.get(field))
        for item in review.get("conditions", []):
            lines.append("- " + " · ".join(safe(item.get(key, "")) for key in
                         ("when", "measure", "responsible", "deadline", "verification")))
    lines.extend(["", "## Alcance y evidencia", ""])
    lines.extend(f"- **{key}** · {safe(case['scope'].get(key, 'pendiente'))}" for key in SCOPE_FIELDS)
    lines.extend(["", "| Criterio | Juicio | Fundamento | Referencias |",
                  "|---|---|---|---|"])
    for key in CRITERIA:
        row = case["criteria"].get(key, {})
        answer = row.get("answer") if key not in result["pending"] else "pendiente"
        lines.append(f"| {key} | {answer} | {safe(row.get('rationale', ''))} | "
                     f"{safe(', '.join(row.get('source_ids', [])))} |")
    lines.extend(["", "### Fuentes", ""])
    for key, source in case["sources"].items():
        lines.append("- " + " · ".join(safe(s) for s in (key, source["kind"], source["reference"],
                                                      source["location"], source["date"], source["access"])))
    if "profile" in result:
        profile = result["profile"]
        heading = "Perfil emitible" if result["state"] == "emittable" else "Diagnóstico interno · uso restringido"
        lines.extend(["", f"## {heading}", ""])
        for key in ("P", "R", "I", "S", "M", "A", "base", "fs", "fM", "fA", "Q0", "X", "capX", "Q"):
            lines.append(f"- {key} = {profile[key]:.2f}")
        lines.append(f"- Categoría PRISMAX: {profile['category']}")
        if category(round(profile["Q"], 2), round(profile["M"], 2)) != profile["category"]:
            lines.append("- El redondeo mostrado cruza visualmente un corte. La categoría usa el valor completo.")
        if profile["alerts"] or profile["x_barriers"]:
            lines.append("- Revisar " + ", ".join(profile["alerts"] + profile["x_barriers"]))
    lines.extend(["", "## Decisión institucional", ""])
    decision = result["institutional_decision"]
    if decision:
        lines.extend(f"- {key} · {safe(decision[key])}" for key in ("authority", "decision", "next_steps",
                                                             "responsible", "deadline", "proof"))
    else:
        lines.append("Pendiente de registro.")
    lines.extend(["", "## Referencia", "",
                  f"Maranzana (2026), PRISMA 1.0. Rúbrica 2026.11. Reglas 1.0-R3. {DOI}", ""])
    return "\n".join(lines)


def audit(case):
    result = assessment(case)
    return {key: result[key] for key in (
        "state", "case_id", "safety", "safety_review", "pending", "required_mode",
        "performed_mode", "versions", "scope_documented", "panel"
    )} | {"recalculated_profile": result.get("profile")}


def compare(before, after, note, public=False):
    if not note.strip():
        raise ValueError("Documentar por qué el alcance es comparable y qué cambió.")
    left, right = assessment(before), assessment(after)
    if left["state"] != "emittable" or right["state"] != "emittable":
        raise ValueError("La comparación de perfiles requiere dos resultados emitibles.")
    if public and any(case["evaluation"]["performed"] != "human_panel" for case in (before, after)):
        raise ValueError("La comparación pública requiere panel humano en ambos casos.")
    scope_changes = [field for field in SCOPE_FIELDS if before["scope"][field] != after["scope"][field]]
    if any(field in scope_changes for field in ("task", "audience", "decisions", "exclusions")):
        raise ValueError("Cambios sustantivos de alcance. Revisar los expedientes.")
    changes = [{
        "criterion": key, "before": before["criteria"][key]["answer"],
        "after": after["criteria"][key]["answer"],
    } for key in CRITERIA if before["criteria"][key]["answer"] != after["criteria"][key]["answer"]]
    dimensions = {key: {"before": left["profile"][key], "after": right["profile"][key]}
                  for key in ("P", "R", "I", "S", "M", "A", "Q0", "X", "capX", "Q")}
    return {"state": "emittable", "compatibility": None if public else note,
            "scope_changes": scope_changes, "versions": left["versions"],
            "modes": [left["performed_mode"], right["performed_mode"]],
            "alerts": [left["profile"]["alerts"], right["profile"]["alerts"]],
            "categories": [left["profile"]["category"], right["profile"]["category"]],
            "criteria": changes, "dimensions": dimensions,
            "map": {"horizontal": "Q", "vertical": "M", "q_cuts": [4, 6], "m_cut_at_q_at_least_6": 6}}


def csv_text(rows, fields):
    buffer = StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=fields, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(rows)
    return buffer.getvalue()


def comparison_map(result):
    """Mapa estático de dos perfiles emitibles. Solo incluye cifras y etiquetas fijas."""
    q = result["dimensions"]["Q"]
    m = result["dimensions"]["M"]
    before_x, after_x = (64 + 40 * float(q[key]) for key in ("before", "after"))
    before_y, after_y = (444 - 40 * float(m[key]) for key in ("before", "after"))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="540" height="530" viewBox="0 0 540 530"
 role="img" aria-labelledby="title desc">
<title id="title">Mapa de regiones PRISMAX</title>
<desc id="desc">Comparación de dos perfiles, Q en el eje horizontal y M en el vertical.</desc>
<rect width="540" height="530" fill="white"/>
<g font-family="sans-serif" fill="#182438" font-size="14">
<text x="64" y="27" font-size="18">Mapa de regiones PRISMAX</text>
<path d="M64 44H224V444H64Z" fill="#f6e5e7"/>
<path d="M224 44H304V444H224Z" fill="#f9ebc9"/>
<path d="M304 204H464V444H304Z" fill="#dcecf4"/>
<path d="M304 44H464V204H304Z" fill="#dcf1e7"/>
<path d="M64 44H464V444H64Z M224 44V444 M304 44V444 M304 204H464"
 fill="none" stroke="#46586c" stroke-width="1"/>
<text x="77" y="70">Bajo el umbral</text>
<text x="232" y="70">Prueba de</text><text x="232" y="89">concepto</text>
<text x="317" y="70">Institucionalizar</text>
<text x="317" y="230">Producto viable</text>
<text x="20" y="245">M</text><text x="253" y="482">Q</text>
<text x="54" y="466">0</text><text x="218" y="466">4</text><text x="298" y="466">6</text>
<text x="450" y="466">10</text><text x="43" y="209">6</text><text x="38" y="50">10</text>
<path d="M{before_x:.4f} {before_y:.4f} L{after_x:.4f} {after_y:.4f}"
 stroke="#182438" stroke-dasharray="4 4"/>
<circle cx="{before_x:.4f}" cy="{before_y:.4f}" r="8" fill="white" stroke="#182438" stroke-width="2"/>
<circle cx="{after_x:.4f}" cy="{after_y:.4f}" r="4" fill="#182438"/>
<circle cx="68" cy="507" r="7" fill="white" stroke="#182438" stroke-width="2"/>
<text x="83" y="512">Antes</text>
<circle cx="149" cy="507" r="4" fill="#182438"/>
<text x="162" y="512">Después</text>
</g>
</svg>
"""
