# Quick start

[Español](quickstart.md)

## 1. Install one Skill

Download **prisma-evaluate.zip** from [Releases](https://github.com/rmaranzana/prisma-skills/releases). Use the [platform guide](platforms.md) to import the ZIP or extract its Skill folder into the right location. For the terminal demo, simply extract it.

## 2. Ask your agent

- **Teacher** · “Use prisma-evaluate to help me assess AI-drafted classroom exercises that I review before distribution. Start with scope and evidence.”
- **School leader** · “Use prisma-design to plan a limited feedback pilot. What controls and human responsibilities should we put in place?”
- **Technical team** · “Use prisma-audit on this anonymized file. Flag insufficient evidence, disagreements and untested controls.”

Use anonymized evidence. Collect judgments and safety conclusions from the people who are responsible for them. Keep open questions pending until they can be supported.

## 3. Run a full example

Inside the extracted `prisma-evaluate` folder, run:

```sh
python scripts/prisma.py status --input assets/ciencias-c01.json
python scripts/prisma.py report --input assets/ciencias-c01.json --output report.md
```

Use `python3` on macOS or Linux if needed, or `py -3` on Windows. Open the generated Markdown file in an editor.

Ciencias C01 is a fictional case from the manual. It records an accompanied assessment and 35 judgments. The result shows **Q0 = 6.84**, **Q = 6.00** and **Producto viable**. The human safety conclusion is «Continuar con condiciones». See the [generated report](demo/ciencias-c01.md).

On a client without script execution, use the Skill to prepare the structured case and run the engine locally. Institutional approval remains a separate decision.
