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

Para preparar un release, ejecutar CI en GitHub y generar los seis ZIPs individuales, el bundle de Skills y SHA256SUMS. Adjuntar los archivos a la versión correspondiente cuando se autorice su publicación. El bundle de Git permite recuperar el repositorio local con su historial mediante git clone -b main RUTA_DEL_BUNDLE.

## Demostración reproducible

El [informe de Ciencias C01](demo/ciencias-c01.md) se generó con el expediente ficticio del manual. Para repetir los pasos y verificar los resultados de la demostración, ejecutá `python tools/demo.py`. El resumen incluye la salida de Seguridad humana, las cifras completas antes de redondear, el cambio de C.2 y los extremos de C.3. El cálculo de C.2 es una reproducción matemática del ejemplo publicado.

La suite de [evaluación de agentes](../benchmark/README.md) permite ensayar la entrevista, la lectura de evidencia y las compuertas en sesiones nuevas. El caso ficticio también está en cada carpeta instalable.
