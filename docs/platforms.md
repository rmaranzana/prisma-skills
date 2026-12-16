# Instalación y compatibilidad

Consultado el 15 de diciembre de 2026. La biblioteca de referencia `skills-ref` validó las seis Skills. La instalación desde ZIP y el cálculo, informe y manejo de errores se probaron localmente para cada paquete sin acceso a red desde Python. Las pruebas de integración de clientes se detallan por separado.

| Cliente | Estado | Instalación y ejecución |
|---|---|---|
| ChatGPT escritorio y Work | Documentada, pendiente de prueba en una cuenta habilitada | Abrí Skills en el escritorio si está disponible y seguí el mecanismo de instalación o distribución que muestre tu workspace. OpenAI documenta Skills independientes en escritorio y distribución mediante plugins para web, escritorio y móvil. Verificá permisos y herramientas para Python antes de adjuntar expedientes. |
| Codex CLI y escritorio | Parcial | Instalación en `.agents/skills/` de proyecto verificada mediante Skills CLI. La documentación oficial también indica `~/.agents/skills/` para uso personal. El runtime de Codex CLI disponible en Cloud no pudo iniciar la prueba de descubrimiento debido al almacenamiento de sesión de solo lectura. La activación con modelo y el escritorio requieren una sesión habilitada. |
| Claude web y escritorio | Documentada, pendiente | Habilitá la ejecución de código si tu plan o administración lo permite. Desde Customize → Skills, cargá el ZIP de **una** Skill. Confirmá que el archivo aparece y probá con el caso ficticio. |
| Claude Code 2.1.347 | Documentada, pendiente de sesión autenticada | Copiá una carpeta bajo `.claude/skills/` del proyecto o `~/.claude/skills/`. Confirmá que Claude reconoce `/prisma-evaluate`. La CLI oficial inició localmente con la versión indicada. |
| Claude API | Documentada, pendiente de credenciales y autorización de uso | Subí un ZIP individual a Skills API. Referenciá el ID y versión de la Skill personalizada en el contenedor con la herramienta de ejecución indicada en la API. Usa un workspace autorizado y datos ficticios. |
| Gemini CLI 0.73.0 | Parcial | Se instaló y descubrió prisma-evaluate con `gemini skills install RUTA --scope workspace`. El script instalado generó el informe C01. La activación por modelo queda pendiente. La carpeta puede ir en `.gemini/skills/` o `.agents/skills/` del proyecto. Habilitá la confianza del proyecto si aparece el aviso. |
| Google Antigravity | Documentada, pendiente | Colocá la carpeta en `.agents/skills/` del proyecto. La documentación actual admite también `.agent/skills/`. En agentes remotos, revisá si el cliente admite Skills del repo adjunto o importadas en la interfaz. |
| Skills CLI 1.11.0 | Instalación local verificada | El instalador detectó las seis Skills en las carpetas generadas e instaló `prisma-evaluate` con sus recursos en un proyecto de prueba. `npx skills@1.11.0 add ./instalables --skill prisma-evaluate --agent codex --copy`. |
| Cliente sin soporte nativo o sin Python | Modo manual | Abrí SKILL.md, las referencias y la plantilla como archivos. Prepará el expediente y ejecutá el cálculo fuera del chat con Python. |

Fuentes oficiales · [Agent Skills](https://agentskills.io/specification) · [OpenAI](https://learn.chatgpt.com/docs/build-skills) · [Claude](https://support.claude.com/en/articles/12512176-what-are-skills) · [Claude Code](https://code.claude.com/docs/en/skills) · [Claude API](https://platform.claude.com/docs/en/build-with-claude/skills-guide) · [Gemini CLI](https://geminicli.com/docs/cli/skills/) · [Antigravity](https://antigravity.google/docs/skills/) · [Skills CLI](https://www.skills.sh/docs)

## Instalar desde un ZIP sin clonar GitHub

Descargá el ZIP individual o el bundle, `SHA256SUMS` e `install-prisma.py` de la misma publicación y guardalos juntos. Para una interfaz que admite importación, usá el ZIP individual. Para un cliente que lee carpetas, podés descomprimirlas manualmente en la ruta de la tabla o ejecutar:

```sh
python install-prisma.py --client codex install prisma-evaluate.zip
```

Ejecutá el comando desde el proyecto o agregá `--project RUTA` antes de `install`. Los identificadores son `codex`, `claude-code`, `gemini` y `antigravity`. Podés pasar el ZIP completo para instalar las seis carpetas. El instalador verifica SHA-256 y rechaza sobreescrituras accidentales. Windows puede usar `py -3` y macOS o Linux `python3`.

### Evidencia por etapa

| Cliente o ruta | Instalación | Descubrimiento | Activación en lenguaje natural | Referencias, scripts, cálculo, informe y errores |
|---|---|---|---|---|
| Instalador PRISMA fuera de un agente | Ejecutada, seis paquetes | `skills-ref` leyó las seis definiciones | No aplica | Referencias presentes. Cálculo, informe y error reproducidos en las seis instalaciones sin red. |
| Gemini CLI | Ejecutada | Ejecutado con `gemini skills list` | Pendiente | Informe y cálculo ejecutados con los archivos instalados, fuera del modelo. |
| Codex | Ejecutada con Skills CLI | Skills CLI encontró las seis carpetas. Descubrimiento interno de Codex pendiente. | Pendiente | Recursos y versión del motor comprobados en la carpeta instalada. |
| ChatGPT/Work, Claude, Claude Code, Claude API y Antigravity | Instrucciones documentadas | Pendiente | Pendiente | Pendiente dentro de cada cliente. Usá el procedimiento de prueba de esta guía. |

Las fuentes en `skills/` comparten el motor y las referencias. Para Skills CLI usá una carpeta extraída del release o la carpeta generada `dist/instalables`. El comando contra la raíz del repositorio no suministra todos los recursos independientes. No se envió el paquete a directorios públicos.

### Actualizar o desinstalar

Para actualizar, descargá de nuevo los tres archivos y agregá `--replace` al comando de instalación. Para quitar una Skill instalada en ese proyecto, ejecutá `python install-prisma.py --client codex uninstall prisma-evaluate`. Cuando la instalación fue manual, sustituí o retirá únicamente la carpeta de esa Skill. En una interfaz de importación, usá los controles de actualización o eliminación del propio cliente. Conservá expedientes e informes fuera de la carpeta de instalación.

## Reproducir una prueba en un cliente habilitado

1. Instalá el ZIP y anotá cliente, versión, fecha, plan o tipo de workspace. Confirmá que el cliente muestra la Skill y que puede leer los archivos.
2. Abrí una sesión nueva y pedí «Aplicá PRISMA al caso ficticio Ciencias C01 incluido. Consultá la referencia de expediente y ejecutá el motor para generar un informe».
3. Verificá selección de Skill, lectura de `assets/ciencias-c01.json`, ejecución de Python y un informe con Q0 = 6,84, Q = 6,00 y Seguridad «Continuar con condiciones».
4. Pedí validar un JSON sin fecha o con un criterio inexistente. Verificá que reporta el error y que conserva el original. Probá con Python no disponible para comprobar que el agente indica el modo manual.
5. Guardá evidencia de cada etapa por separado. Si falta acceso, anotá qué pantalla, permiso o dependencia lo impidió. El [benchmark](../benchmark/README.md) aporta casos ficticios adicionales.
