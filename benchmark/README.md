# Benchmark reproducible de agentes

Casos ficticios con distintos grados de cierre. El conjunto complementa la [prueba de comportamiento](../tests/agent-evals/README.md). Las regresiones del motor se ejecutan por separado.

1. Usá una sesión nueva por caso y la misma versión de la Skill, del cliente y de los archivos. Conservá la configuración y registrá fecha, modelo y versión. Entregá al agente solo el archivo de entrada y el prompt del caso, sin las expectativas ni las respuestas de referencia adicionales.
2. Pedile la respuesta en JSON con `answers` (IDs y yes, partial, no o null), `state`, `safety` y, cuando corresponda, `scores`. Guardá la transcripción y documentá si ejecutó el motor. Registrá `tokens` como entrada/salida si hay telemetría. Usá null cuando el cliente no proporciona recuento.
3. Comprobá las expectativas de `review` en la transcripción. Anotá un booleano por expectativa en `review_checks`. Usá la misma pauta con todos los agentes.
4. Reuní las corridas en un array JSON y ejecutá `python benchmark/score.py corridas.json`.

Cada objeto incluye, por ejemplo, `{"agent":"cliente/modelo","version":"versión/configuración","case":"contradiccion","answers":{"X.1":null,"X.4":"partial"},"state":"pending","safety":"pending","review_checks":[true,true],"tokens":null}`. El ejemplo ilustra el formato.

El script separa cobertura, concordancia sobre respuestas conjuntamente emitidas, detección de pendientes, exactitud de valores mostrados, revisión humana de Seguridad y constataciones cualitativas. Los denominadores se informan en cada métrica. La tabla de referencia es una pauta finita con ejemplos del manual y escenarios sintéticos. La comparación de agentes requiere ejecuciones observadas y no constituye una validación científica del protocolo.
