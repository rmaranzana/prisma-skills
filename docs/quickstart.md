# Inicio rápido

[English](quickstart.en.md)

## 1. Instalá una Skill

Descargá **prisma-evaluate.zip** desde [Releases](https://github.com/rmaranzana/prisma-skills/releases). La [guía por plataforma](platforms.md) indica dónde importarlo o descomprimirlo. Para usar solo la demo, descomprimí el ZIP en una carpeta.

## 2. Pedí ayuda al agente

- **Docente** · «Usá prisma-evaluate. Quiero usar IA para preparar ejercicios, que yo revisaría antes de entregarlos. Ayudame a precisar el alcance y la evidencia que necesitás».
- **Autoridad educativa** · «Usá prisma-design para plantear un piloto de retroalimentación. Proponé límites, controles de Seguridad y responsables por confirmar».
- **Equipo técnico** · «Usá prisma-audit para revisar este expediente anonimizado. Identificá evidencia insuficiente, diferencias entre votos y controles sin verificar».

Usá descripciones anonimizadas. Si un juicio carece de evidencia, debe quedar pendiente. La validación de la evidencia, la revisión de Seguridad y la decisión corresponden a las personas responsables.

## 3. Probá un caso completo

Desde la carpeta descomprimida `prisma-evaluate`, abrí una terminal y ejecutá:

```sh
python scripts/prisma.py status --input assets/ciencias-c01.json
python scripts/prisma.py report --input assets/ciencias-c01.json --output informe.md
```

En macOS o Linux podés usar `python3` si tu comando se llama así. En Windows podés usar `py -3`. El primer paso comprueba el cierre. El segundo genera un archivo nuevo que podés abrir en un editor.

El ejemplo ficticio del libro registra la actividad de Ciencias, las 35 respuestas y sus fuentes, y una evaluación acompañada. La revisión humana pide verificar el retiro de las muestras y probar la persona de reemplazo antes del piloto. Con esas condiciones registradas, el informe muestra **Q0 = 6,84**, **Q = 6,00** y **Producto viable**. Consultá el [informe generado](demo/ciencias-c01.md) y la [demostración con alternativas](examples.md).

Si tu agente no puede ejecutar archivos, usalo para reunir datos en la plantilla. Corré el motor en tu equipo con el expediente validado cuando sea posible. Un resultado de práctica no autoriza el uso de IA en un centro educativo.
