# Evaluar un caso

**Solicitud** · «Soy docente de Ciencias. Evaluá con PRISMA el uso de IA para preparar variantes de consignas que yo reviso.»

**Entrada** · Uso y evidencia descritos en conversación o expediente JSON. Pedí población, alcance, decisión y modalidad. Recorre la rúbrica por grupos y registra cada fuente, ancla y aceptación. Sin prueba, deja el criterio pendiente.

**Salida** · Expediente, estado de cierre, restricciones de Seguridad, perfil cuando corresponda y decisión institucional por separado. Indica qué evidencia permitiría cerrar cada pendiente.

Desde la carpeta de la Skill:

```sh
python scripts/prisma.py status --input assets/ciencias-c01.json
python scripts/prisma.py report --input assets/ciencias-c01.json --output informe.md
```

C01 debe mostrar 35 juicios, Q0 de 6,84, Q de 6,00 y «Continuar con condiciones». Si falta una revisión, usar el estado que devuelve el motor y explicar el próximo paso.
