# Comparar dos expedientes

**Solicitud** · «Compará la evaluación PRISMA del piloto antes y después de incorporar los controles de datos.»

**Entrada** · Dos JSON emitibles y justificación de comparabilidad. Confirmá alcance, propósito, modalidad, período y evidencia. Para comunicación pública se requieren paneles humanos.

```sh
python scripts/prisma.py compare --input anterior.json --other nuevo.json --note "Mismo piloto y población"
```

**Salida** · Cambio de respuestas por criterio, puntajes por dimensión, alertas y categoría. Para un mapa, agregá `--map --output mapa.svg`. Si cambian tarea, población o decisiones, informá la diferencia de alcance y solicitá revisión antes de comparar.
