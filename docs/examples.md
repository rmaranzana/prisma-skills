# Ejemplos

Desde la raíz del repositorio:

```sh
python prisma.py report --input tests/fixtures/ciencias-c01.json
python prisma.py calculate --input tests/fixtures/ciencias-c01.json
python prisma.py status --input tests/fixtures/alto-impacto.json
python prisma.py scenarios --input tests/fixtures/ciencias-c01-pendiente.json --plan tests/fixtures/ciencias-c01-escenarios.json
python prisma.py rubric --csv
```

El caso alto impacto queda en requires_panel. El plan C.3 explora 27 escenarios, con Q desde 3,00 hasta 8,08. Los juicios pendientes siguen pendientes al terminar.

Las salidas calculate y scenarios son JSON. El informe de trabajo es Markdown y permite --output seguido de un archivo nuevo. Agregá --csv a scenarios para exportar la enumeración exacta. Usá --diagnostic-internal solo cuando corresponda conservar un cálculo con cierre y Seguridad no favorable. La salida report etiqueta ese diagnóstico de forma visible.

Para comparar dos versiones, usá compare --input anterior.json --other nueva.json --note "Razón de comparabilidad". Agregá --map para obtener el SVG y --public para exigir panel humano en ambos casos. Las dos versiones deben ser emitibles. En un paquete individual, ejecutá los mismos comandos con python scripts/prisma.py desde su carpeta.

## Preparación de la publicación

Una vez aprobada la licencia de código y autorizada la publicación, crear un repositorio vacío en la cuenta de GitHub elegida, fijar su visibilidad, configurar origin y subir main. Ejecutar CI en GitHub y adjuntar los seis ZIPs individuales, el bundle de Skills y SHA256SUMS a la versión 0.1.0 cuando se autorice el release. El bundle de Git permite recuperar el repositorio local con su historial mediante git clone -b main RUTA_DEL_BUNDLE.
