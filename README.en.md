![PRISMA Skills. Educational AI assessment. Method by Rodrigo Maranzana.](media/banner.svg)

# PRISMA Skills

[![Release de GitHub](https://img.shields.io/github/v/release/rmaranzana/prisma-skills)](https://github.com/rmaranzana/prisma-skills/releases/latest)
[![CI de GitHub](https://github.com/rmaranzana/prisma-skills/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/rmaranzana/prisma-skills/actions/workflows/ci.yml)
[![Six Skills on Skills.sh](https://img.shields.io/badge/Skills.sh-6%20skills-24292f)](docs/distribution.md#skillssh)

[Español](README.md) · [Quick start](docs/quickstart.en.md) · [Downloads](https://github.com/rmaranzana/prisma-skills/releases) · [Official book](https://doi.org/10.5281/zenodo.24211785)

PRISMA helps teachers, education leaders and technical teams make decisions about a concrete AI use. These six Agent Skills guide evidence collection, assessment and safety review. A local engine applies the published scoring rules and distinguishes the PRISMA score from the PRISMAX protection and equity extension.

| I want to… | Use |
|---|---|
| Assess a practice or prepare a review panel | **prisma-evaluate** |
| Define a pilot and plan evidence collection | **prisma-design** |
| Turn gaps and safety conditions into actions | **prisma-improve** |
| Audit a case, its evidence or its votes | **prisma-audit** |
| Compare compatible cases or versions | **prisma-compare** |
| Interpret protection, equity and critical caps | **prismax-evaluate** |

1. Download a Skill ZIP and follow [your client's installation steps](docs/platforms.md). The bundle contains all six standalone folders.
2. Ask “Use prisma-evaluate. Our team is considering AI to draft science activities. Help me identify the evidence we should collect.”
3. Have the responsible people confirm the judgments and review safety. The output can be an issuable profile, a list of open questions or a restriction, depending on the evidence and review.

The [fictional Ciencias C01 report](docs/demo/ciencias-c01.md) shows Q0 = 6.84, Q = 6.00 and the human safety outcome «Continuar con condiciones». The institution retains authority over its decisions.

The local engine supports Python 3.11–3.14. Scoring requires no account, connection or external dependencies. See the [compatibility matrix](docs/platforms.md) for the evidence supporting each platform and for manual alternatives.

## Install from the repository

With Node.js and npm, run the command from your project and choose your agent. We verified this installation from GitHub’s default branch. It installs the six Skills with the engine and rubric. The v1.0.0 release also provides standalone ZIPs.

```sh
npx skills add rmaranzana/prisma-skills
```

With Claude Code 2.1.275 or later, the repository can act as a marketplace once its distribution manifests are available. In Claude Code:

```text
/plugin install prisma-skills --marketplace rmaranzana/prisma-skills
```

See the Skills.sh catalog status, OpenAI, Anthropic and Cursor packages, and client validation results. [Distribution guide](docs/distribution.md)

Original code is MIT-licensed. Methodological content adapted from the book remains under CC BY 4.0. [Attribution](NOTICE.md) · [Methodology](docs/methodology-conformance.md) · [Privacy](docs/privacy.md)
