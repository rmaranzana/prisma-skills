# Trazabilidad metodológica

Se trabajó con el único PDF adjunto al registro de Zenodo. Aunque lleva editorial en el nombre, la portada legal consigna el ISBN 978-631-03-0491-5 y la licencia CC BY 4.0. La suma MD5 publicada coincide con el archivo descargado. El manifiesto también registra SHA-256 y fecha. El registro consultado ofrecía un PDF y carecía de CSV adjuntos. [Zenodo](https://zenodo.org/records/24211785)

| Fuente | Verificación |
|---|---|
| Capítulos 3–4 y Anexo A, pp. 63–77 | Preguntas y anclas en dos modos de extracción del PDF. Contraste independiente de los 35 IDs, preguntas, anclas, pesos, criticidad y polaridad con las planillas completas de C01. Referencia por fila. |
| Capítulo 5, Anexo C, p. 93, Anexo D | Fórmulas y cortes cotejados con la hoja de cierre renderizada. Regresiones de límites, casos ordinales y categorías. |
| Capítulos 6–7 y Anexo B, p. 79 | Modalidades, escalamiento, cierre ordinal, prioridad de Seguridad y decisiones registrables. |
| Capítulos 8–9 y Anexo C, pp. 81–97 | Alcance, incertidumbre y sensibilidad. El fixture C01 recoge los 35 juicios, notas fuente y páginas de las planillas llenas (pp. 84–92). |

Para Ciencias C01 se transcribieron literalmente los juicios y las notas de fuente de cada criterio. El contexto y el registro de Seguridad se adaptaron al formato JSON. Los identificadores de participantes son roles ficticios. El aval se conserva como autorización pendiente en el expediente base.

Las regresiones reproducen la base 6,84/6,00, la mejora 7,45, el rango 3,00–8,08 y el ejemplo de consolidación 3,50. El motor usa la calibración de referencia. La sensibilidad entregada varía respuestas; las calibraciones experimentales quedan fuera de esta versión. Las afirmaciones de fidelidad se limitan a la rúbrica cotejada y a las reglas y resultados verificados por pruebas. La validez empírica y la concordancia de agentes quedan pendientes de evaluación.


Para repetir el cotejo sin incorporar el PDF al repositorio, descargalo desde el registro y ejecutá `python tools/verify_rubric.py RUTA_AL_PDF`. El script comprueba SHA-256, los 35 IDs, pesos, anclas, polaridades y criticidad en ambos anexos. Requiere pdftotext solo para esta auditoría. Las pruebas comparan Q0, el escenario de mejora y el extremo superior exploratorio con una segunda expresión a 110 cifras, antes de verificar el formato de dos decimales.

En §6.4–6.6, la independencia del voto incluye haberlo registrado antes de acceder a los de otras personas. Un panel se mantiene pendiente si esa condición no se documenta o si aparece evidencia material por incorporar. La adjudicación debe provenir de fuera de la composición del panel. Las conclusiones de Seguridad se registran por separado y siguen el orden de §6.7.
