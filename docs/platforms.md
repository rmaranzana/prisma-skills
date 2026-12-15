# Instalación por plataforma

Documentación consultada el 15 de diciembre de 2026. Las rutas corresponden a los clientes indicados y a la documentación disponible en esa fecha. La ejecución aislada de los ZIPs se verificó con Python 3.12 local. El binario disponible de Codex CLI (0.172.0-alpha.2) no pudo iniciar su servicio de descubrimiento en el filesystem de solo lectura. La instalación y activación en los clientes de la tabla sigue sin verificación.

| Cliente y versión documentada | Carpeta o importación | Scripts y disponibilidad |
|---|---|---|
| Codex CLI (guía que documenta 0.176.0), extensión y escritorio | Descomprimir el ZIP individual en `.agents/skills/` del proyecto o `~/.agents/skills/` para ámbito personal. El cliente detecta SKILL.md dentro de cada carpeta. | Requiere acceso a archivos y Python en el entorno de ejecución. |
| ChatGPT y Work | La documentación distingue Skills independientes en escritorio y distribución a web, escritorio y móvil mediante plugins. Usar la interfaz Skills donde esté disponible. La importación directa del ZIP de esta entrega no está verificada. | Depende del cliente, restricciones del workspace y disponibilidad de ejecución. Usar el modo de instrucciones si no hay entorno para scripts. |
| Claude Code (documentación vigente) | Colocar carpeta descomprimida en `.claude/skills/` o `~/.claude/skills/`. | Python y permisos de ejecución locales según la sesión. |
| Claude API (documentación del endpoint Skills) | La API admite ZIP individual con carpeta raíz de la Skill, o archivos individuales. | Capacidad de Skills y ejecución de código habilitadas en la API. Requiere acceso al workspace de Claude. |
| Claude interfaz conversacional | Revisar la configuración de Skills y capacidades del plan en el producto antes de usar un ZIP. | Uso sin instalación comprobada. |
| Gemini CLI (documentación vigente) | Descomprimir en `.gemini/skills/` o `.agents/skills/` de proyecto. También admite instalar desde una carpeta local mediante `gemini skills install RUTA`. | Aprobar la ejecución según el cliente. Requiere Python para cálculo. |
| Antigravity (documentación vigente) | `.agents/skills/` por defecto. La documentación mantiene compatibilidad con `.agent/skills/`. Las sesiones remotas pueden cargar Skills del repositorio adjunto o personalizadas desde la interfaz. | Los scripts dependen del entorno y los permisos. |
| Cliente sin soporte nativo o sin filesystem | Usar SKILL.md y las referencias como instrucciones en modo manual. Copiar la plantilla JSON si el cliente puede devolver texto. | Ejecutar la CLI en otro entorno. Tratar las salidas conversacionales como preparación de expediente. |

El ZIP contiene un directorio cuyo nombre coincide con name. Para carga individual elegir el ZIP de una sola Skill. El bundle sirve para extraer las seis carpetas y elegir cuáles instalar. Los paquetes incluyen el motor y sus datos, con Python 3.11+ como requisito de ejecución.

Fuentes oficiales: [Agent Skills](https://agentskills.io/specification) · [OpenAI](https://learn.chatgpt.com/docs/build-skills) · [Claude Code](https://code.claude.com/docs/en/skills) · [Claude API](https://platform.claude.com/docs/en/build-with-claude/skills-guide) · [Gemini CLI](https://geminicli.com/docs/cli/skills/) · [Antigravity](https://antigravity.google/docs/skills/)
