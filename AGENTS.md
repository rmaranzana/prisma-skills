# PRISMA Skills

El manual del manifiesto es la fuente normativa. Conservá una sola rúbrica, calibración y motor en core/. Rehacé la distribución con tools/build.py. Ejecutá python -m unittest discover -s tests y probá los ZIPs aislados con tools/check_dist.py.

Los fixtures deben ser ficticios y rastreables. Conservá la diferencia entre propuesta, confirmación humana y decisión institucional. Los cambios normativos requieren cita y regresión. La publicación requiere autorización explícita y decisión de licencia de código.

Para la distribución directa, ejecutá `python tools/marketplaces.py --sync` cuando cambien las fuentes. Editá el motor en core/, las referencias comunes en skills/_shared/references y las fichas en distribution/listing.json. Conservá los recursos generados para que cada Skill se instale por separado. Antes de preparar un paquete, ejecutá `python tools/marketplaces.py --check`.
