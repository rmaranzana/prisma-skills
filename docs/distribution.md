# Distribución de PRISMA Skills

Esta candidata empaqueta el motor de **PRISMA Skills v1.0.0** y la rúbrica **2026.11**, con reglas de aplicación **1.0-R3**. `core/` contiene el motor y los datos normativos que se mantienen. Los recursos copiados en cada Skill se regeneran para que los clientes puedan instalar una carpeta sin acceder al resto del repositorio. Los paquetes comparten esas mismas carpetas.

## Descargas

Para instalar la versión publicada, elegí un [ZIP individual o el bundle v1.0.0](https://github.com/rmaranzana/prisma-skills/releases/tag/v1.0.0). Para probar una candidata de directorios, descargá el artefacto de **Paquetes de directorios** cuando la rama esté disponible en GitHub. También se puede producir en un checkout con `python tools/marketplaces.py`.

| Archivo candidato | Punto de entrada |
|---|---|
| `prisma-skills-openai-1.0.0.zip` | `plugin.json` con el esquema Agent Plugins 1.0.0 y la extensión `com.openai`. Incluye `.codex-plugin/plugin.json` para clientes que usan el formato de compatibilidad. |
| `prisma-skills-anthropic-1.0.0.zip` | `.claude-plugin/plugin.json` y `.claude-plugin/marketplace.json` para prueba local. El directorio oficial lee los archivos de GitHub. |
| `prisma-skills-cursor-1.0.0.zip` | `.cursor-plugin/plugin.json` en la raíz para un único plugin. El formulario de Cursor recibe la URL del repositorio. |
| `SHA256SUMS` | Huellas de los tres ZIPs candidatos. Los artefactos de la release original tienen su propio manifiesto. |

Los paquetes incluyen el [icono prismático](../media/plugin-icon.png), el [archivo fuente vectorial](../media/plugin-icon.svg) y el [texto de las fichas en español e inglés](marketplace-listings.md). Las licencias MIT y CC BY 4.0 se aplican según el [aviso de atribución](../NOTICE.md).

## Skills.sh

El 16 de diciembre de 2026, las seis fichas devolvieron HTTP 200 y un título con el identificador de la Skill y el repositorio correspondiente. Cada ficha puede abrirse desde esta tabla.

| Skill | Ficha |
|---|---|
| prisma-audit | [Skills.sh](https://www.skills.sh/rmaranzana/prisma-skills/prisma-audit) |
| prisma-compare | [Skills.sh](https://www.skills.sh/rmaranzana/prisma-skills/prisma-compare) |
| prisma-design | [Skills.sh](https://www.skills.sh/rmaranzana/prisma-skills/prisma-design) |
| prisma-evaluate | [Skills.sh](https://www.skills.sh/rmaranzana/prisma-skills/prisma-evaluate) |
| prisma-improve | [Skills.sh](https://www.skills.sh/rmaranzana/prisma-skills/prisma-improve) |
| prismax-evaluate | [Skills.sh](https://www.skills.sh/rmaranzana/prisma-skills/prismax-evaluate) |

El comando público `npx skills add rmaranzana/prisma-skills` instaló seis definiciones desde la rama principal. En ese estado, las carpetas instaladas carecían de scripts y archivos de la rúbrica. La candidata incorpora esos recursos y las seis instalaciones en el repositorio local reproducen C01 sin red. Una vez integrada la candidata, repetí el comando público en un proyecto vacío para verificar la ruta de extremo a extremo. La prueba de preparación desactivó la telemetría y no generó registros de instalación para impulsar la indexación. [Documentación de Skills CLI](https://www.skills.sh/docs)

## SkillsMP

El endpoint público `GET /api/v1/skills/search?creator=rmaranzana` devolvió cero resultados el 16 de diciembre de 2026. La búsqueda por `prisma-evaluate` devolvió cero resultados y `prisma-skills` mostró un repositorio de otro autor. La URL de detalle ensayada para `prisma-evaluate` devolvió 404. Las seis fichas quedan pendientes de descubrimiento en SkillsMP.

Al integrar la candidata, repetí la búsqueda por autor y contrastá las rutas de GitHub. Si sigue sin aparecer, consultá al soporte de SkillsMP con la URL del repositorio y pedí el procedimiento vigente de indexación. La documentación pública consultada describe la búsqueda, sin establecer un flujo de envío verificable para este repositorio. [API oficial](https://skillsmp.com/docs/api) · [Contacto y proyecto](https://skillsmp.com/about)

## Verificación por entorno

| Entorno | Evidencia de esta candidata | Paso pendiente |
|---|---|---|
| Instalación para Codex mediante Skills CLI | Seis carpetas instaladas desde la candidata local. Los scripts instalados calculan y generan el informe sin red. | Repetir con la URL pública después de integrar la candidata. |
| Plugin OpenAI, ChatGPT y Codex | Manifiesto portable validado con el esquema oficial. Se probaron los scripts de las seis Skills dentro del ZIP extraído. Codex CLI en este entorno no mostró el catálogo temporal en su inventario. | Probar descubrimiento y ejecución desde una sesión del plugin en ChatGPT y Codex, con acceso a scripts. |
| Anthropic | Claude Code instaló el catálogo local y mostró las seis Skills. Pasó el validador de Claude Code 2.1.347. Las seis Skills ejecutaron el motor desde la carpeta que instaló el cliente y desde el ZIP aislado. | Portal del directorio, escaneo y revisión. En Claude web o Cowork, confirmar que el entorno puede ejecutar los scripts. |
| Cursor | El validador del template oficial pasó con el plugin individual dentro de un catálogo temporal. Sus seis Skills ejecutaron el motor en el ZIP extraído. | Instalar, descubrir y activar con Cursor en una cuenta habilitada. |

Los scripts requieren Python 3.11–3.14 y un entorno que permita ejecutar archivos. La prueba funcional ejecuta `calculate` y `report` sobre el ejemplo incluido, reproduce Q0 **6,84**, Q **6,00** y «Continuar con condiciones», y comprueba que el motor devuelve un error ante un expediente inexistente. Se bloqueó la red de los procesos Python durante la prueba.

En un cliente habilitado, pedile «Usá prisma-evaluate con el expediente ficticio incluido, consultá la referencia y ejecutá el motor para generar el informe». Si la Skill puede leer el expediente pero carece de Python, archivos o permisos, debe preparar el expediente y dejar el cálculo pendiente. El agente solo puede mostrar puntajes o categorías que provengan de una ejecución válida para ese expediente.

## Publicación y credenciales

### OpenAI

En el portal de Plugins, elegí la organización, el proyecto y la identidad de desarrollador verificada. Un propietario de la organización puede enviar el paquete o conceder **Apps Management Write**. Cargá el ZIP de OpenAI, revisá las comprobaciones y la ficha bilingüe y probá el ejemplo en ChatGPT y Codex. Al aprobar el envío, completá las declaraciones del portal, solicitá revisión y elegí el momento de publicar una vez aprobado. El paquete contiene Skills y scripts locales. [Carga, revisión y publicación](https://developers.openai.com/plugins/deploy/submission.md)

### Anthropic

Se requiere un plan pago de Claude y un rol habilitado. Conectá en Claude tu cuenta de GitHub con permiso de escritura. En **Submit new → Plugin bundle**, usá `rmaranzana/prisma-skills`, raíz del repositorio, y la rama o el tag que tenga estos manifiestos. Validá el commit y el icono, revisá el uso de datos y las declaraciones del portal. El webhook es opcional y requiere acceso de administración en GitHub. La aprobación de PRISMA para publicación se mantiene como paso explícito, incluso si el portal ofrece publicación automática. [Portal de Anthropic](https://claude.ai/directory/manage) · [Instrucciones oficiales](https://claude.com/docs/plugins/submit)

### Cursor

En el formulario de publicación, usá la URL de un repositorio o ref donde `.cursor-plugin/plugin.json` esté en la raíz y las seis carpetas estén presentes. Iniciá sesión con la cuenta que hará el envío, confirmá los datos de contacto y usá el texto bilingüe de la ficha. Probá la ejecución con el terminal de Cursor antes de enviar la candidatura a revisión. [Formulario de publicación](https://cursor.com/marketplace/publish) · [Plantilla oficial](https://github.com/cursor/plugin-template)

## Reproducir los paquetes y las pruebas

```sh
python tools/marketplaces.py --sync
python tools/marketplaces.py --check
python tools/marketplaces.py
python tools/check_marketplaces.py --npx
```

El último comando instala Skills CLI 1.11.0 si npm todavía no lo tiene en caché, prueba el checkout local y ejecuta los motores sin red. Para replicar las pruebas adicionales, el workflow especifica el esquema de Agent Plugins, el validador anclado de Cursor y la versión de Claude Code. Los manifiestos y los recursos sincronizados están versionados para que un cliente pueda instalarlos directamente desde Git. [Workflow de construcción](../.github/workflows/marketplaces.yml)
