# Expediente y comandos

Usá la plantilla JSON. Conservá fecha, versión, propósito, idioma, alcance, modalidades solicitada y realizada, roles, vínculos y conflictos. Cada fuente incluye tipo, referencia, ubicación, fecha y nivel de acceso. Registrá procedencia de propuestas asistidas por IA con fecha, proveedor, modelo, versión de instrucciones y fuentes. Podés registrar el historial en copias versionadas sin borrar rondas previas.

- Modalidades: self, accompanied, human_panel y model_panel. Propósitos: internal, external_formal y public_cross_institution.
- Criterios: IDs canónicos de la rúbrica. Campos answer, anchor (el mismo valor ordinal de answer), rationale, source_ids, status, case_version y confirmed_by. Valores yes, partial, no y null. status puede ser proposed, confirmed o pending. En acompañada, documentar reviewed_by y review_notes por criterio. La rúbrica da el texto completo de cada ancla.
- Panel por criterio: panel.round_id, panel.votes con voter, answer, rationale, source_ids, case_version y round_id. panel.closure registra case_version, round_id y dispositions, por persona (accept u objeto con objection). Adjudication requiere reviewer, competence, rationale, answer y source_ids.
- Seguridad: outcome, scope, reviewer, case_version y scenarios. Ante stop, registrar la orden y razón. Para salida condicionada, incluir conditions con when (prior o follow_up), measure, responsible, deadline y verification. La revisión acompañada contiene reviewer, case_version y safety_reviewed.

Los comandos toman una ruta JSON y escriben a stdout o a un archivo nuevo mediante --output. Código 0 indica ejecución válida, incluso si el estado sigue pendiente. Código 2 indica error de uso o datos inválidos. Los decimales completos de JSON se representan como cadenas. Usá report en Markdown para lectura humana. Los comandos calculate y report admiten --diagnostic-internal únicamente para expedientes ya cerrados con salida interna. Status informa cobertura sin cálculo. Panel consolida votos; audit revisa el estado y recalcula si la emisión está permitida.

Scenarios requiere --plan con hypothesis, options por criterio pendiente y exclude opcional con combinaciones incompatibles. La lista exacta admite --csv. Rubric admite --csv. Para comparación usar compare con --other, --note y opcionalmente --public o --csv.
