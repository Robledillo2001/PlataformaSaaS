# Plataforma SaaS de gestión de fincas

Para ejecutar el proyecto se necesita:

- Python 3.
- Node.js y npm.
- PostgreSQL.
- Una conexión a Internet para consultar el servicio WFS del Catastro y cargar los mapas.

Las dependencias específicas de Python y JavaScript se instalan siguiendo los pasos indicados a continuación.

## 1. Descripción del proyecto

Aplicación web desarrollada como parte de una prueba técnica para gestionar fincas y consultar las parcelas catastrales que intersectan con ellas.

Permite registrar fincas mediante geometrías en formato WKT, calcular su superficie, consultar el servicio WFS del Catastro y visualizar en un mapa la finca junto con las parcelas encontradas.

La aplicación está dividida en un backend desarrollado con Python y FastAPI y un frontend desarrollado con React.

## 2. Funcionalidades principales

- Registrar fincas indicando nombre, geometría WKT y sistema de referencia de coordenadas (CRS).
- Validar las geometrías antes de realizar los cálculos.
- Calcular la superficie de las fincas en hectáreas.
- Consultar las parcelas catastrales mediante el servicio WFS del Catastro.
- Calcular las intersecciones entre las fincas y las parcelas.
- Obtener las superficies y porcentajes de ocupación.
- Guardar las fincas aunque la consulta al Catastro falle.
- Consultar el listado y el detalle de las fincas registradas.
- Visualizar las fincas y sus parcelas en un mapa interactivo.

## 3. Tecnologías utilizadas

### Backend

- **Python:** lenguaje de programación.
- **FastAPI:** desarrollo de la API REST.
- **Shapely:** validación y operaciones geométricas.
- **PyProj:** transformación entre sistemas de referencia de coordenadas.
- **Requests:** peticiones HTTP al servicio WFS.
- **PostgreSQL:** almacenamiento de la información.
- **Psycopg:** conexión con PostgreSQL.
- **Pytest:** pruebas automatizadas.

### Frontend

- **React:** biblioteca para desarrollar la interfaz de usuario.
- **Vite:** herramienta de desarrollo y compilación.
- **React Router:** navegación entre páginas.
- **React Leaflet y Leaflet:** visualización de mapas.
- **CSS Modules:** organización de los estilos por componentes.

## 4. Estructura del proyecto

PlataformaSaaS/
├── backend/
│   ├── test/
│   │   ├── test_api.py
│   │   ├── test_geometrias.py
│   │   └── test_catastro.py
│   ├── catastro.py
│   ├── database.py
│   ├── geometrias.py
│   ├── main.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── styles/
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── package.json
│   ├── package-lock.json
│   └── index.html
├── AI_LOG.md
├── README.md
├── RESULTADOS.md
├── resultados.json
└── .gitignore

## 5. Requisitos previos

Para ejecutar el proyecto se necesita:

- Python.
- Node.js y npm.
- PostgreSQL.
- Una conexión a Internet para consultar el servicio WFS del Catastro y cargar los mapas.

## 6. Instalación y configuración

### 6.1. Configuración de PostgreSQL

1. Instalar PostgreSQL.
2. Crear una base de datos llamada `dendron`.
3. Importar el archivo `dendron.sql`, que contiene la estructura de las tablas y datos de prueba:

```bash
psql -U postgres -d dendron -f dendron.sql
```

La importación debe realizarse sobre una base de datos vacía.

El archivo incluye ejemplos de fincas con diferentes resultados de consulta al Catastro.

### 6.2. Configuración del backend

Desde la carpeta `backend`, crear y activar un entorno virtual:

```bash
python -m venv .venv
.venv\Scripts\activate
```

Instalar las dependencias:

```bash
pip install -r requirements.txt
```

Crear el archivo `.env` dentro de `backend`:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=dendron
DB_USER=postgres
DB_PASSWORD=tu_contraseña
CATASTRO_WFS_URL=https://ovc.catastro.meh.es/INSPIRE/wfsCP.aspx
```

Sustituir `tu_contraseña` por la contraseña configurada en PostgreSQL.

### 6.3. Configuración del frontend

Abrir otra terminal dentro de la carpeta `frontend`:

```bash
cd frontend
```

Instalar las dependencias:

```bash
npm install
```


# Los siguientes comandos se ejecutan desde la carpeta raíz del proyecto, abriendo una terminal independiente para el backend y otra para el frontend.

## 7. Ejecución del proyecto

### 7.1. Iniciar el backend

Desde la carpeta `backend`, con el entorno virtual activado:

```bash
uvicorn main:app --reload
```

La API estará disponible en:

`http://127.0.0.1:8000`

La documentación interactiva de FastAPI estará disponible en:

`http://127.0.0.1:8000/docs`

### 7.2. Iniciar el frontend

Desde la carpeta `frontend`:

```bash
npm run dev
```

Vite mostrará la dirección local de la aplicación, normalmente:

`http://localhost:5173`

## 8. Endpoints principales de la API

| Método | Endpoint | Descripción |
|---|---|---|
| POST | `/fincas` | Registrar una finca. |
| GET | `/fincas` | Obtener el listado de fincas. |
| GET | `/fincas/{id}` | Consultar el detalle de una finca. |
| GET | `/health` | Comprobar el estado de la API y la conexión con PostgreSQL. |

El registro de una finca utiliza un cuerpo JSON con los campos `nombre`, `geometria` y `crs`.

Ejemplo:

```json
{
  "nombre": "Finca de prueba",
  "geometria": "POLYGON ((-3.7 40.4, -3.6 40.4, -3.6 40.5, -3.7 40.5, -3.7 40.4))",
  "crs": "EPSG:4326"
}
```

## 9. Decisiones técnicas

- **Shapely y PyProj:** se utilizan para separar las operaciones geométricas de las transformaciones de coordenadas.
- **PostgreSQL:** permite almacenar las fincas y los resultados de las consultas.
- **Almacenamiento de WKT:** las geometrías se guardan como texto WKT, mientras que Shapely se encarga de las operaciones geométricas. No se utiliza PostGIS.
- **Consulta WFS:** se utiliza el servicio público del Catastro para obtener las parcelas candidatas y posteriormente calcular las intersecciones exactas.
- **Separación backend/frontend:** permite mantener la lógica de negocio y la interfaz de usuario independientes.
- **CSS Modules:** evita conflictos entre los estilos de los distintos componentes.

## 10. Gestión de errores y limitaciones

La consulta al Catastro puede finalizar en tres estados:

- `ok`: el servicio ha respondido correctamente y se han procesado las parcelas devueltas.
- `vacio`: la consulta se ha realizado correctamente, pero no se han encontrado parcelas.
- `fallida`: se ha producido un error durante la consulta o el procesamiento de la respuesta.

La finca se guarda en PostgreSQL antes de realizar la consulta catastral. De esta forma, aunque el servicio externo no esté disponible, el registro de la finca se conserva y se almacena el estado y el motivo del error cuando corresponde.

Entre las limitaciones actuales se encuentran:

- La consulta depende de la disponibilidad y el tiempo de respuesta del servicio WFS del Catastro.
- La visualización del mapa requiere conexión a Internet.
- Las operaciones geométricas se realizan con Shapely y no mediante PostGIS.
- No se ha implementado procesamiento en segundo plano para las consultas catastrales.

## 11. Pruebas

El backend dispone de pruebas automatizadas para comprobar las operaciones geométricas, las respuestas del servicio Catastro y los endpoints de la API.

Para ejecutarlas, desde la carpeta `backend` y con el entorno virtual activado:

```bash
python -m pytest -v
```

En la última ejecución se obtuvieron **19 pruebas superadas**.

Las pruebas del servicio Catastro utilizan respuestas controladas, por lo que no dependen de que el servicio externo esté disponible durante su ejecución.

## 12. Posibles mejoras futuras

Con más tiempo de desarrollo se podrían incorporar:

- Uso de PostGIS para almacenar y consultar geometrías directamente en PostgreSQL.
- Procesamiento de consultas catastrales en segundo plano.
- Mejoras en la gestión y visualización de errores.
- Incorporación de filtros y búsquedas en el listado de fincas.
- Ampliación de las pruebas de integración.
- Incorporación de nuevas capas geográficas de interés.
