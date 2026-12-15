# Auditar un expediente

**Solicitud** · «Auditá con PRISMA este expediente y los votos. Indicame qué inconsistencias impiden cerrar.»

**Entrada** · Copia de expediente, versión, fuentes y, cuando corresponda, registro de votos y decisiones previas.

```sh
python scripts/prisma.py audit --input expediente.json
python scripts/prisma.py panel --input expediente.json
```

Usá el segundo comando únicamente en un expediente de panel. **Salida** · Hallazgo, criterio o registro afectado, evidencia, efecto sobre el cierre y prueba correctiva. Un dato inválido se devuelve para corrección en una copia. Una objeción de Seguridad permanece visible incluso si las medianas coinciden.
