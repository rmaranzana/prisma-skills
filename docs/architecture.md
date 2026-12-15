# Arquitectura

Los archivos de core/ versionan la rúbrica, calibración y contrato de datos. El validador de Python implementa el esquema aplicable y la plantilla sirve para iniciar un expediente. Los campos criteria, sources y participants son objetos indexados por ID. El lector JSON detecta duplicados antes de crear objetos de Python. Una respuesta pendiente usa null y los pesos provienen de la rúbrica.

El motor matemático separa cálculo puro, consolidación de votos, cierre del expediente y compuerta humana. Decimal usa 80 cifras para el cálculo de referencia. El cálculo reconoce cubos exactos en la malla de pesos, usa una raíz cuadrada directa para s² y conserva la precisión completa disponible para clasificar. JSON serializa decimales como cadenas para evitar pérdida al cargar datos. Markdown muestra dos decimales.

El algoritmo de escenarios enumera hasta 20.000 combinaciones con exclusiones explícitas. Cuando el espacio excede el límite y las opciones son independientes, halla extremos por monotonicidad. Las categorías observadas se limitan a las combinaciones enumeradas. Los casos cerrados se comparan mediante la misma compuerta y con versiones compatibles. Los cambios de tarea, destinatarios, decisiones o exclusiones obligan a revisar la comparabilidad. Un mapa muestra Q y M con los cortes del libro.

El software valida la estructura y las afirmaciones registradas, incluidas las de identidad, independencia y estado de las pruebas. La verificación material y la autenticidad de actuaciones humanas corresponden a las personas responsables. El historial se conserva como expedientes y rondas versionados por el equipo. La CLI crea archivos de salida nuevos para preservar los anteriores.

Cada ZIP contiene una copia de los archivos comunes. Las copias se generan con fecha de cabecera fija, orden estable y un manifiesto de SHA-256. Las Skills fuente comparten las referencias de skills/_shared e instalan sus recursos a través del build. La compatibilidad binaria de ZIP se comprueba con el mismo entorno de compresión. El cálculo opera sin dependencias de ejecución fuera de la biblioteca estándar.
