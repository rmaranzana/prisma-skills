# Preparación de v1.0.0

Candidata para revisión. La versión de software es 1.0.0. La metodología continúa siendo PRISMA 1.0, rúbrica 2026.11 y reglas de aplicación 1.0-R3.

| Área | Resultado verificable |
|---|---|
| Fuente normativa | SHA-256 del PDF oficial y cotejo de los 35 criterios en anexos A y C. No se incluyó el PDF en el código ni en los ZIPs. |
| Regresión de cálculo | C01 Q0 = 6,835302784488631574… y Q = 6. Mejora = 7,451690085351831893… Rango = 3 a 8,084475. Consolidación = 3,50. |
| Seguridad y cierre | Votos independientes documentados, objeciones materiales y de Seguridad, exclusión de adjudicadores del panel y salidas con evidencia literal. Validación de JSON y compatibilidad de lectura con expedientes anteriores. |
| Artefactos | Seis ZIPs, bundle, instalador, SHA256SUMS y carpetas autónomas. Verificación aislada de instalación, actualización, desinstalación, cálculo, informe y errores. |
| Estándar | Seis validaciones en `skills-ref` en el commit f130f348f502d9804278a617f86929846896d2e9 del proyecto Agent Skills. |
| Plataformas | Prueba parcial de Gemini CLI y del instalador Skills CLI para Codex. Matriz por etapa y procedimiento para clientes con cuenta habilitada. |
| Agentes | Benchmark reproducible con pauta, casos y agregación sin llamadas a modelos. La concordancia entre agentes requiere sesiones observadas. |
| Difusión | Banner de repositorio, imagen de vista social, anuncio cuadrado y texto de lanzamiento. |

Comprobaciones locales en Linux con Python 3.12:

```sh
python -m unittest discover -s tests -v
python tools/verify_rubric.py RUTA_AL_PDF
python tools/demo.py
python tools/build.py --require-validator --output dist/v1.0.0
python tools/check_dist.py --dist dist/v1.0.0
```

La CI del pull request ejecuta la matriz Ubuntu, Windows y macOS con Python 3.11–3.14 y publica los paquetes como artefacto de revisión. El tag estable exige versión coincidente, historial de `main`, CI satisfactoria y verificación de SHA-256.

## Intervenciones para el lanzamiento

- Aprobar el pull request, la fusión y el tag público `v1.0.0`. El flujo del tag publica la release y adjunta los paquetes.
- Ejecutar las validaciones con cuentas autorizadas donde falten en la [matriz](platforms.md). En API o modelos de pago, obtener autorización antes de las llamadas.
- Aplicar la [imagen de vista social](../media/open-graph.png) desde Settings → Social preview si se desea activar esa vista en GitHub. Publicar anuncios o registrar el proyecto en directorios externos requiere autorización.

[Notas de la release](release-notes.md) · [Instalación](platforms.md) · [Trazabilidad](methodology-conformance.md)
