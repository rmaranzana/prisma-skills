![PRISMA Skills. Evaluación de IA en educación. Método de Rodrigo Maranzana.](media/banner.svg)

# PRISMA Skills

[![Release de GitHub](https://img.shields.io/github/v/release/rmaranzana/prisma-skills)](https://github.com/rmaranzana/prisma-skills/releases/latest)
[![CI de GitHub](https://github.com/rmaranzana/prisma-skills/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/rmaranzana/prisma-skills/actions/workflows/ci.yml)
[![Skills.sh · seis fichas](https://img.shields.io/badge/Skills.sh-6%20skills-24292f)](docs/distribution.md#skillssh)

[English](README.en.md) · [Inicio rápido](docs/quickstart.md) · [Descargas](https://github.com/rmaranzana/prisma-skills/releases) · [Libro oficial](https://doi.org/10.5281/zenodo.24211785)

PRISMA ayuda a docentes, autoridades y equipos técnicos a decidir cómo usar IA en una actividad educativa concreta. Las Skills guían la documentación de evidencias, la evaluación y la revisión de controles. Un motor local aplica la rúbrica publicada y distingue el puntaje PRISMA de la ampliación PRISMAX de Protección y equidad.

| Si querés… | Elegí |
|---|---|
| Evaluar una práctica o preparar un panel | **prisma-evaluate** |
| Diseñar un piloto y decidir qué evidencia reunir | **prisma-design** |
| Convertir brechas y condiciones de Seguridad en acciones | **prisma-improve** |
| Revisar un expediente, sus fuentes o sus votos | **prisma-audit** |
| Comparar dos casos o dos versiones compatibles | **prisma-compare** |
| Interpretar Protección y equidad y el efecto del máximo crítico | **prismax-evaluate** |

1. Descargá el ZIP individual de la publicación y seguí la [instalación según tu cliente](docs/platforms.md). También podés extraer las seis carpetas desde el bundle.
2. Pedile al agente «Usá prisma-evaluate. Mi equipo quiere usar IA para preparar consignas de Ciencias. Ayudame a determinar qué evidencia necesitamos».
3. Revisá los juicios y la Seguridad con las personas responsables. El resultado puede ser un perfil, un conjunto de preguntas pendientes o una indicación de detener el uso, según la evidencia y el cierre.

El [informe ficticio de Ciencias C01](docs/demo/ciencias-c01.md) muestra Q0 = 6,84, Q = 6,00 y la salida humana «Continuar con condiciones». Una categoría ofrece orientación para la revisión. Las decisiones y autorizaciones siguen a cargo de la institución.

El motor requiere Python 3.11–3.14. El cálculo funciona sin cuenta, red ni dependencias externas. Consultá la [matriz de compatibilidad](docs/platforms.md) para conocer qué se probó en cada cliente y usar el modo manual cuando sea necesario.

## Instalación desde el repositorio

Con Node.js y npm, ejecutá el comando desde tu proyecto y elegí tu agente. Este método usa la rama principal de GitHub y requiere que allí estén integrados los recursos generados. La versión v1.0.0 publicada ofrece los ZIPs autónomos.

```sh
npx skills add rmaranzana/prisma-skills
```

En Claude Code 2.1.275 o posterior, el mismo repositorio puede actuar como catálogo cuando contiene los manifiestos de distribución. En una sesión de Claude Code:

```text
/plugin install prisma-skills --marketplace rmaranzana/prisma-skills
```

Consultá las fichas de Skills.sh, los paquetes de OpenAI, Anthropic y Cursor, y las pruebas de cada cliente. [Distribución y descubrimiento](docs/distribution.md)

Código original bajo MIT. Rúbrica, reglas y ejemplos adaptados del libro bajo CC BY 4.0. [Atribución y alcance](NOTICE.md) · [Trazabilidad metodológica](docs/methodology-conformance.md) · [Privacidad](docs/privacy.md) · [Desarrollo y verificación](docs/architecture.md)
