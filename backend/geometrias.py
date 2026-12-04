# importacion de elementos
from shapely import wkt
from pyproj import CRS, Transformer
from shapely.ops import transform
import math

def validar_geometria(geometria_wkt):
    try:
        # Convertimos el texto WKT en una geometria
        geometria = wkt.loads(geometria_wkt)

        # Comprobar que sea un poligono
        if geometria.geom_type not in ["Polygon", "MultiPolygon"]:
            raise ValueError("La geometria debe ser un poligono")

        # Comprobar que la geometria sea valida
        if not geometria.is_valid:
            raise ValueError("La geometria no es valida")

        # Comprobar que tenga superficie
        if geometria.area <=0:
            raise ValueError("La geometria no tiene superficie")

        return geometria

    except Exception as error:
        raise ValueError(f"Error en la geometria: {error}")


# Obtener Valores Metricos
def obtener_crs_metrico(geometria, crs_origen):
    # Comprobar que el CRS de origen existe
    try:
        crs = CRS.from_user_input(crs_origen)
    except Exception:
        raise ValueError("El sistema de coordenadas no es valido")

    # Transformar la geometria a coordenadas geograficas
    transformador_geo = Transformer.from_crs(
        crs,
        "EPSG:4326",
        always_xy=True
    )

    geometria_geo = transform(
        transformador_geo.transform,
        geometria
    )

    # Calcular la zona UTM correspondiente
    longitud = geometria_geo.centroid.x
    zona = math.floor((longitud + 180) / 6) + 1

    # Limitar la zona UTM a valores validos
    zona = max(1, min(zona, 60))

    # Devolver el CRS metrico ETRS89
    return CRS.from_epsg(25800 + zona)



def calcular_superficie_ha(geometria, crs_origen):

    # Obtener el CRS metrico correspondiente
    crs_destino = obtener_crs_metrico(
        geometria,
        crs_origen
    )

    # Transformar la geometria al CRS metrico
    transformador_metrico = Transformer.from_crs(
        crs_origen,
        crs_destino,
        always_xy=True
    )

    geometria_metrica = transform(
        transformador_metrico.transform,
        geometria
    )

    # Calcular superficie en hectareas
    superficie_ha = geometria_metrica.area / 10000

    return superficie_ha


def calcular_interseccion(geometria_finca, geometria_parcela):
    """
    Calcula la superficie de una parcela que queda dentro de una finca.
    Ambas geometrías deben estar en el mismo CRS métrico.
    """

    interseccion = geometria_finca.intersection(geometria_parcela)

    superficie_m2 = interseccion.area

    return interseccion, superficie_m2