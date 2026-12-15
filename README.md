# PRISMA Skills

[English](README.en.md)

Agent Skills para diseñar, evaluar, mejorar, auditar y comparar usos de IA en educación con PRISMA y PRISMAx. Incluye un motor local en Python para cálculos reproducibles y revisión humana de Seguridad. El motor requiere Python 3.11 o posterior. Las personas evaluadoras confirman la evidencia, revisan Seguridad y registran la decisión institucional.

## Elegí una Skill

| Skill | Cuándo usarla |
|---|---|
| prisma-evaluate | Evaluar un uso concreto, reanudar un expediente o preparar una evaluación acompañada o un panel. |
| prisma-design | Delimitar una propuesta y planificar controles, evidencia y piloto. |
| prisma-improve | Convertir brechas y condiciones en acciones verificables. |
| prisma-audit | Comprobar trazabilidad, juicios, votos, cálculo y reglas de cierre. |
| prisma-compare | Comparar casos documentados o versiones metodológicamente compatibles. |
| prismax-evaluate | Interpretar Protección y equidad, el indicador X y el límite del puntaje. |

## Probá el ejemplo

Desde este repositorio, ejecutá el caso ficticio del manual:

```sh
python prisma.py report --input tests/fixtures/ciencias-c01.json
```

Ciencias C01 obtiene **Q0 = 6,84**, **Q = 6,00** y **Producto viable**. La revisión humana consignada en el ejemplo es **Continuar con condiciones**. La autorización del piloto corresponde a la dirección.

## Instalación

Ejecutá `python tools/build.py` para generar seis ZIPs individuales, las seis carpetas instalables, un ZIP con todas las Skills y un archivo SHA256SUMS en `dist/`. Elegí un paquete de esa carpeta y seguí la [guía por cliente](docs/platforms.md). Si tu cliente no tiene Skills nativas, podés abrir el archivo SKILL.md como guía y usar la CLI en tu equipo.

Una vez instalada, podés pedirle al agente «Aplicá PRISMA al uso de IA de mi equipo para preparar material de clase. Guiame para reunir la evidencia». El agente debería preguntar por el alcance, las personas afectadas y el propósito del informe. Describí el caso con datos anonimizados y conservá el expediente para reanudarlo.

## Verificación y disponibilidad

```sh
python -m unittest discover -s tests -v
python tools/build.py
python tools/check_dist.py
```

[Ejemplos](docs/examples.md) · [Arquitectura](docs/architecture.md) · [Trazabilidad](docs/methodology-conformance.md) · [Privacidad](docs/privacy.md) · [Atribución](NOTICE.md)

La rúbrica se basa en la versión publicada del manual de Rodrigo Maranzana. El código original se distribuye bajo MIT. El contenido adaptado del manual conserva CC BY 4.0. [Manual](https://doi.org/10.5281/zenodo.24211785)
