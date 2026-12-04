
# ============================================================
# IMPORTACION DE LIBRERIAS
# ============================================================

# FastAPI permite crear la API REST.
# HTTPException permite devolver errores HTTP controlados.
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

# Pydantic permite validar los datos que recibimos en la API.
from pydantic import BaseModel

# PyProj permite transformar coordenadas entre distintos CRS.
from pyproj import Transformer

# Shapely permite trabajar con geometrías y realizar transformaciones.
from shapely.ops import transform
from shapely import wkt
from shapely.geometry import mapping


# ============================================================
# IMPORTACION DE MODULOS PROPIOS
# ============================================================

# Función para conectarnos a PostgreSQL.
from database import obtener_conexion

# Funciones para validar geometrías y calcular superficies.
from geometrias import (
    validar_geometria,
    calcular_superficie_ha,
    calcular_interseccion,
    obtener_crs_metrico
)

# Funciones para consultar y procesar los datos del Catastro.
from catastro import (
    consultar_catastro,
    interpretar_respuesta_xml,
    transformar_parcela
)


# ============================================================
# MODELO DE DATOS DE ENTRADA
# ============================================================

# Define los datos que debe enviar el usuario
# cuando registra una nueva finca.
class FincaEntrada(BaseModel):

    nombre: str
    geometria: str
    crs: str


# ============================================================
# INICIALIZACION DE FASTAPI
# ============================================================

# Creamos la aplicación y configuramos su documentación.
app = FastAPI(
    title="DENDRON API",
    description="API para la gestion y analisis de fincas agrícolas",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)
# ============================================================
# CONVERTIR GEOMETRIAS A GEOJSON
# ============================================================

def convertir_a_geojson(geometria_wkt, crs_origen):

    # Convertimos el texto WKT en una geometría Shapely.
    geometria = wkt.loads(geometria_wkt)

    # Creamos el transformador al sistema geográfico WGS84.
    transformador = Transformer.from_crs(
        crs_origen,
        "EPSG:4326",
        always_xy=True
    )

    # Transformamos las coordenadas.
    geometria_geografica = transform(
        transformador.transform,
        geometria
    )

    # Convertimos la geometría al formato GeoJSON.
    return mapping(geometria_geografica)

# ============================================================
# ACTUALIZAR EL ESTADO DE CATASTRO
# ============================================================

# Actualiza el estado de la consulta catastral de una finca.
#
# Estados posibles:
# - pendiente: todavía no se ha procesado Catastro.
# - ok: se han encontrado y procesado parcelas.
# - vacio: Catastro no ha encontrado parcelas.
# - fallida: se ha producido un error.
#
# El motivo permite guardar una explicación cuando sea necesario.
def actualizar_estado_catastro(finca_id, estado, motivo=None):

    # Abrimos una conexión con PostgreSQL.
    conexion = None

    try:
        conexion = obtener_conexion()

        # Ejecutamos la actualización.
        with conexion.cursor() as cursor:

            cursor.execute(
                """
                UPDATE fincas
                SET estado_catastro = %s,
                    motivo_catastro = %s
                WHERE id = %s
                """,
                (estado, motivo, finca_id)
            )

        # Confirmamos los cambios.
        conexion.commit()

    except Exception:

        # Si algo falla, deshacemos los cambios.
        conexion.rollback()

        # Propagamos el error para que lo gestione la función superior.
        raise

    finally:

        # Cerramos siempre la conexión.
        conexion.close()


# ============================================================
# PROCESAR PARCELAS DEL CATASTRO
# ============================================================

# Recibe una finca ya registrada y obtiene las parcelas catastrales
# que se encuentran dentro de ella o que intersectan con sus límites.
def procesar_catastro(finca_id, geometria_finca, crs_origen):

    # --------------------------------------------------------
    # 1. OBTENER EL CRS METRICO DE LA FINCA
    # --------------------------------------------------------

    # Seleccionamos automáticamente la zona UTM correspondiente
    # a la ubicación de la finca.
    crs_metrico = obtener_crs_metrico(
        geometria_finca,
        crs_origen
    )

    # Creamos el transformador del CRS original al CRS métrico.
    transformador_metrico = Transformer.from_crs(
        crs_origen,
        crs_metrico,
        always_xy=True
    )

    # Transformamos la geometría de la finca.
    finca_metrica = transform(
        transformador_metrico.transform,
        geometria_finca
    )

    # Calculamos la superficie de la finca en metros cuadrados.
    superficie_finca_m2 = finca_metrica.area

    # --------------------------------------------------------
    # 2. CALCULAR EL BBOX PARA CONSULTAR CATASTRO
    # --------------------------------------------------------

    # Catastro necesita recibir la zona de búsqueda en coordenadas
    # geográficas.
    transformador_geo = Transformer.from_crs(
        crs_origen,
        "EPSG:4326",
        always_xy=True
    )

    # Transformamos la finca a coordenadas geográficas.
    finca_geografica = transform(
        transformador_geo.transform,
        geometria_finca
    )

    # Obtenemos los límites geográficos:
    # longitud mínima, latitud mínima,
    # longitud máxima y latitud máxima.
    bbox = finca_geografica.bounds

    # --------------------------------------------------------
    # 3. CONSULTAR EL SERVICIO WFS DEL CATASTRO
    # --------------------------------------------------------

    # Realizamos la petición al servicio oficial del Catastro.
    respuesta = consultar_catastro(bbox)

    # Interpretamos el XML y obtenemos las parcelas.
    parcelas = interpretar_respuesta_xml(respuesta)

    # Si no se encuentran parcelas, actualizamos el estado
    # y terminamos el procesamiento.
    if parcelas is None:

        actualizar_estado_catastro(
            finca_id,
            "vacio",
            None
            # geometria,
            # finca.crs
        )

        return 0,"vacio"

    # --------------------------------------------------------
    # 4. CALCULAR LAS INTERSECCIONES
    # --------------------------------------------------------

    # Aquí almacenaremos únicamente las parcelas que intersectan
    # con la finca y sus resultados geométricos.
    parcelas_resultado = []

    # Recorremos todas las parcelas obtenidas del Catastro.
    for parcela in parcelas:

        # Transformamos la parcela desde su CRS original
        # al mismo CRS métrico que utiliza la finca.
        geometria_parcela = transformar_parcela(
            parcela["geometria"],
            parcela["crs"],
            crs_metrico
        )

        # Calculamos la intersección entre finca y parcela.
        # El resultado contiene la geometría recortada
        # y su superficie en metros cuadrados.
        interseccion, superficie_dentro = calcular_interseccion(
            finca_metrica,
            geometria_parcela
        )

        # Si no hay superficie compartida, ignoramos la parcela.
        if superficie_dentro <= 0:
            continue

        # Calculamos la superficie total de la parcela.
        superficie_parcela = geometria_parcela.area

        # Evitamos divisiones entre cero.
        if superficie_parcela <= 0:

            raise RuntimeError(
                f"La parcela {parcela['refcat']} tiene superficie nula"
            )

        # ----------------------------------------------------
        # 5. CALCULAR SUPERFICIES Y PORCENTAJES
        # ----------------------------------------------------

        # Convertimos la superficie de metros cuadrados
        # a hectáreas.
        ha_dentro = superficie_dentro / 10000

        # Porcentaje de la superficie de la finca
        # que ocupa esta parcela.
        pct_finca = (
            superficie_dentro / superficie_finca_m2
        ) * 100

        # Porcentaje de la superficie total de la parcela
        # que queda dentro de la finca.
        pct_parcela = (
            superficie_dentro / superficie_parcela
        ) * 100

        # ----------------------------------------------------
        # 6. GUARDAR LA GEOMETRIA RECORTADA
        # ----------------------------------------------------

        # Creamos un transformador inverso para recuperar
        # la geometría en el CRS original de la finca.
        transformador_inverso = Transformer.from_crs(
            crs_metrico,
            crs_origen,
            always_xy=True
        )

        # Transformamos la intersección al CRS original.
        geometria_recortada = transform(
            transformador_inverso.transform,
            interseccion
        )

        # Guardamos los resultados en una lista temporal.
        parcelas_resultado.append({

            "refcat": parcela["refcat"],

            # Convertimos la geometría recortada a formato WKT
            # para almacenarla en PostgreSQL.
            "geometria_wkt": geometria_recortada.wkt,

            "ha_dentro": ha_dentro,
            "pct_finca": pct_finca,
            "pct_parcela": pct_parcela
        })

    # --------------------------------------------------------
    # 7. GUARDAR LAS PARCELAS EN POSTGRESQL
    # --------------------------------------------------------

    # Abrimos una conexión independiente para guardar
    # todas las parcelas y actualizar el estado de la finca.
    conexion = None

    try:
        conexion = obtener_conexion()
        with conexion.cursor() as cursor:

            # Recorremos los resultados calculados.
            for parcela in parcelas_resultado:

                # Insertamos cada parcela en la tabla parcelas.
                cursor.execute(
                    """
                    INSERT INTO parcelas (
                        finca_id,
                        refcat,
                        geometria_wkt,
                        ha_dentro,
                        pct_finca,
                        pct_parcela
                    )
                    VALUES (%s, %s, %s, %s, %s, %s)
                    """,
                    (
                        finca_id,
                        parcela["refcat"],
                        parcela["geometria_wkt"],
                        parcela["ha_dentro"],
                        parcela["pct_finca"],
                        parcela["pct_parcela"]
                    )
                )

            # Si todas las parcelas se han guardado,
            # marcamos la capa de Catastro como correcta.
            cursor.execute(
                """
                UPDATE fincas
                SET estado_catastro = %s,
                    motivo_catastro = NULL
                WHERE id = %s
                """,
                ("ok", finca_id)
            )

        # Confirmamos todos los INSERT y el UPDATE juntos.
        conexion.commit()

    except Exception:

        # Si falla cualquier inserción, deshacemos toda
        # esta segunda transacción para evitar datos parciales.
        conexion.rollback()

        raise

    finally:

        # Cerramos la conexión.
        conexion.close()

    # Devolvemos el número de parcelas guardadas.
    return len(parcelas_resultado), "ok"


# ============================================================
# RUTA PRINCIPAL
# ============================================================

# Endpoint de bienvenida para comprobar que la API funciona.
@app.get("/")
def inicio():

    return {
        "mensaje": "Bienvenido a DENDRON API",
        "estado": "funcionando"
    }


# ============================================================
# COMPROBAR CONEXION CON POSTGRESQL
# ============================================================

# Endpoint para comprobar que la API y la base de datos
# están disponibles.
@app.get("/health")
def comprobar_estado():

    conexion = None

    try:

        conexion = obtener_conexion()

        with conexion.cursor() as cursor:

            # Ejecutamos una consulta sencilla.
            cursor.execute("SELECT 1")

            resultado = cursor.fetchone()

        return {
            "api": "funcionando",
            "postgresql": "conectado",
            "resultado": resultado[0]
        }

    except Exception as error:

        # Devolvemos un error 503 si la base de datos
        # no está disponible.
        raise HTTPException(
            status_code=503,
            detail=f"Error de conexion con PostgreSQL: {error}"
        )

    finally:

        if conexion is not None:
            conexion.close()


# ============================================================
# REGISTRAR UNA NUEVA FINCA
# ============================================================


@app.post("/fincas")
def crear_finca(finca: FincaEntrada):

    # 1. Validar geometría y calcular superficie
    try:
        geometria = validar_geometria(finca.geometria)

        superficie = calcular_superficie_ha(
            geometria,
            finca.crs
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    # 2. Guardar la finca en PostgreSQL
    conexion = None

    try:
        conexion = obtener_conexion()

        with conexion.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO fincas (
                    nombre,
                    superficie_ha,
                    crs,
                    geometria_wkt,
                    estado_catastro
                )
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id
                """,
                (
                    finca.nombre,
                    superficie,
                    finca.crs,
                    finca.geometria,
                    "pendiente"
                )
            )

            finca_id = cursor.fetchone()[0]

        conexion.commit()

    except Exception as error:
        if conexion is not None:
            conexion.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Error al registrar la finca: {error}"
        )

    finally:
        if conexion is not None:
            conexion.close()

    # 3. Procesar Catastro
    numero_parcelas = 0
    estado = "fallida"
    motivo = None

    try:
        numero_parcelas, estado = procesar_catastro(
            finca_id,
            geometria,
            finca.crs
        )

    except Exception as error:
        estado = "fallida"
        motivo = str(error)

        try:
            actualizar_estado_catastro(
                finca_id,
                estado,
                motivo
            )

        except Exception as error_db:
            motivo += (
                f". Además, no se pudo actualizar el estado: {error_db}"
            )

    # 4. Devolver resultado
    return {
        "id": finca_id,
        "nombre": finca.nombre,
        "superficie_ha": superficie,
        "parcelas_encontradas": numero_parcelas,
        "capas": [
            {
                "capa": "catastro",
                "estado": estado,
                "motivo": motivo
            }
        ]
    }



# ============================================================
# CONSULTAR TODAS LAS FINCAS
# ============================================================

# Devuelve un listado resumido de las fincas registradas.
@app.get("/fincas")
def obtener_fincas():

    conexion = None

    try:

        conexion = obtener_conexion()

        with conexion.cursor() as cursor:

            cursor.execute(
                """
                SELECT id, nombre, superficie_ha
                FROM fincas
                ORDER BY id
                """
            )

            resultados = cursor.fetchall()

        # Convertimos los resultados de PostgreSQL
        # en una lista de objetos JSON.
        return [
            {
                "id": fila[0],
                "nombre": fila[1],
                "superficie_ha": (
                    float(fila[2])
                    if fila[2] is not None else None
                )
            }
            for fila in resultados
        ]

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=f"Error al consultar las fincas: {error}"
        )

    finally:

        if conexion is not None:
            conexion.close()


# ============================================================
# CONSULTAR UNA FINCA POR SU IDENTIFICADOR
# ============================================================

# Devuelve todos los detalles de una finca:
# geometría, superficie, parcelas y estado de Catastro.
@app.get("/fincas/{finca_id}")
def obtener_finca(finca_id: int):

    conexion = None

    try:

        conexion = obtener_conexion()

        with conexion.cursor() as cursor:

            # Consultamos los datos principales de la finca.
            cursor.execute(
                """
                SELECT
                    id,
                    nombre,
                    superficie_ha,
                    estado_catastro,
                    motivo_catastro,
                    crs,
                    geometria_wkt
                FROM fincas
                WHERE id = %s
                """,
                (finca_id,)
            )

            finca = cursor.fetchone()

            # Si no existe, devolvemos un error 404.
            if finca is None:

                raise HTTPException(
                    status_code=404,
                    detail="Finca no encontrada"
                )

            # Consultamos las parcelas asociadas a la finca.
            cursor.execute(
                """
                SELECT
                    refcat,
                    ha_dentro,
                    pct_finca,
                    pct_parcela,
                    geometria_wkt
                FROM parcelas
                WHERE finca_id = %s
                ORDER BY refcat
                """,
                (finca_id,)
            )

            parcelas = cursor.fetchall()

        # Construimos la respuesta JSON.
        return {
            "id": finca[0],
            "nombre": finca[1],
            "superficie_ha": (
                float(finca[2])
                if finca[2] is not None else None
            ),

            # Geometría original de la finca en WKT.
            "geometria": finca[6],

            # Geometría de la finca convertida a GeoJSON.
            "geojson": convertir_a_geojson(
                finca[6],
                finca[5]
            ),

            "crs": finca[5],

            # Datos de las parcelas que intersectan con la finca.
            "parcelas": [
                {
                    "refcat": parcela[0],
                    "ha_dentro": float(parcela[1]),
                    "pct_finca": float(parcela[2]),
                    "pct_parcela": float(parcela[3]),

                    # Geometría recortada en WKT.
                    "geometria": parcela[4],

                    # Geometría recortada en GeoJSON.
                    "geojson": convertir_a_geojson(
                        parcela[4],
                        finca[5]
                    ),

                    "crs": finca[5]
                }
                for parcela in parcelas
            ],

            # Estado de la consulta catastral.
            "capas": [
                {
                    "capa": "catastro",
                    "estado": finca[3],
                    "motivo": finca[4]
                }
            ]
        }

    except HTTPException:

        raise

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=f"Error al consultar la finca: {error}"
        )

    finally:

        if conexion is not None:
            conexion.close()
