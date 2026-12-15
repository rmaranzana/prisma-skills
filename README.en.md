# PRISMA Skills

[Español](README.md)

Six Agent Skills for planning, evaluating, improving, auditing and comparing concrete AI uses in education. The Spanish rubric follows PRISMA 1.0, rubric 2026.11 and application rules 1.0-R3. All six packages run the same local Python 3.11+ engine. Human reviewers confirm evidence and determine the safety outcome. Institutional decision-makers authorize any activity.

| Skill | Outcome |
|---|---|
| prisma-evaluate | Documented assessment, open questions and an issuable profile when conditions are met. |
| prisma-design | Scope, controls, planned evidence and pilot review. |
| prisma-improve | Evidence-based actions and verification steps. |
| prisma-audit | Traceability findings and recalculation where allowed. |
| prisma-compare | Compatible profile differences and a PRISMAX region map. |
| prismax-evaluate | Protection and equity indicator, critical cap and Q score. |

Run the fictional case from the published manual:

```sh
python prisma.py report --input tests/fixtures/ciencias-c01.json
```

Ciencias C01 has Q0 = 6.84 and Q = 6.00, with the category Producto viable. Its documented human safety outcome is Continuar con condiciones. Reports use the original Spanish terms.

Run `python tools/build.py`, then unpack the selected ZIP from `dist/` and follow the [platform installation guide](docs/platforms.md). In an instructions-only client, ask the assistant to help prepare a structured case file and run the CLI locally. Try “Use PRISMA to help me assess how our teaching team drafts activities with AI.”

See the [source and conformance record](docs/methodology-conformance.md), [privacy guide](docs/privacy.md), and [attribution notice](NOTICE.md). The original code is MIT-licensed. Methodological material adapted from the manual remains under CC BY 4.0. [Published manual](https://doi.org/10.5281/zenodo.24211785)
