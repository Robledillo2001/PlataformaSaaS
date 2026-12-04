# Registro de uso de inteligencia artificial (AI_LOG)

## 1. Herramientas utilizadas

- **ChatGPT (OpenAI):** apoyo en el aprendizaje de Python, desarrollo del procesamiento geoespacial, resolución de errores y revisión de resultados.
- **Gemini (Google):** consulta y orientación sobre cómo organizar la estructura de carpetas y archivos del proyecto.

## 2. Uso de la inteligencia artificial

Las herramientas de IA se han utilizado como apoyo durante el desarrollo de la prueba técnica:

- Aprender los fundamentos de Python necesarios para desarrollar la solución.
- Comprender el funcionamiento de Shapely y PyProj.
- Resolver dudas sobre sistemas de referencia de coordenadas (CRS).
- Consultar el funcionamiento del servicio WFS del Catastro.
- Revisar y corregir errores durante el desarrollo.
- Consultar cómo organizar la estructura del proyecto y separar sus diferentes componentes.
- Comprender las consultas a PostgreSQL y la estructura de la aplicación.
- Recibir explicaciones paso a paso sobre el código desarrollado.

Las respuestas de las herramientas se han utilizado como orientación y se han contrastado mediante la ejecución del código, la revisión de los resultados y su comparación con los requisitos del enunciado.

## 3. Errores y limitaciones detectados

### Caso 1. Formato de resultados.json

En una primera propuesta, ChatGPT incluyó campos adicionales y nombres de propiedades que no coincidían exactamente con el formato exigido en el enunciado.

**Cómo se detectó:** se comparó la propuesta con el esquema JSON proporcionado en el documento de la prueba.

**Solución:** se corrigieron los nombres de las propiedades y se adaptó la estructura para cumplir el formato solicitado.

### Caso 2. Descripción de React

En una primera propuesta, ChatGPT describió React incorrectamente como un lenguaje de programación.

**Cómo se detectó:** al revisar la descripción de las tecnologías, se identificó que React es una biblioteca de JavaScript.

**Solución:** se corrigió la descripción para reflejar su función como biblioteca utilizada para desarrollar interfaces de usuario.

## 4. Verificación del trabajo

Los resultados y las soluciones propuestas por las herramientas de IA se han comprobado mediante:

- Ejecución de los scripts de Python.
- Comprobación de las geometrías con Shapely.
- Verificación de las transformaciones de coordenadas con PyProj.
- Consulta de datos reales del servicio WFS del Catastro.
- Comparación de las superficies calculadas con los valores declarados por Catastro.
- Ejecución de las pruebas automatizadas con `pytest`, con un resultado de 19 pruebas superadas.
- Revisión del formato de los archivos generados frente al enunciado.

La responsabilidad de revisar y validar el código y los resultados corresponde al desarrollador.