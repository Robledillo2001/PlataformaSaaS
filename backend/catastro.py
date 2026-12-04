# Importar librerias
import os
import requests
import xml.etree.ElementTree as ET

# Importar funciones de geometria
from shapely import wkt
from shapely.geometry import shape
from shapely import from_wkt
from shapely.geometry import box
from shapely.ops import transform
from pyproj import Transformer
from shapely.geometry import Polygon, MultiPolygon

# Obtener la URL del Catastro desde .env
from dotenv import load_dotenv

load_dotenv()
URL_CATASTRO = os.getenv(
    "CATASTRO_WFS_URL",
    "https://ovc.catastro.meh.es/INSPIRE/wfsCP.aspx"
)


# Consultar parcelas del Catastro mediante WFS
def consultar_catastro(bbox):

    parametros ={
        "service": "WFS",
        "version": "2.0.0",
        "request": "GetFeature",
        "typeNames": "CP.CadastralParcel",
        "srsName":"EPSG:4258",
        "bbox": f"{bbox[1]},{bbox[0]},{bbox[3]},{bbox[2]},EPSG:4326"
    }

    try:
        respuesta = requests.get(
            URL_CATASTRO,
            params=parametros,
            timeout=30
        )

        respuesta.raise_for_status()

        return respuesta.text

    except requests.exceptions.Timeout:
        raise RuntimeError("El Catastro ha superado el tiempo de espera")

    except requests.exceptions.RequestException as error:
        raise RuntimeError(f"Error al consultar el Catastro: {error}")

# Interpretar la respuesta XML del Catastro
def interpretar_respuesta_xml(xml_texto):

    try:
        # Convertir el texto XML en un arbol de elementos
        raiz = ET.fromstring(xml_texto)

        # Definir los espacios de nombres
        namespaces = {
            "wfs": "http://www.opengis.net/wfs/2.0",
            "cp": "http://inspire.ec.europa.eu/schemas/cp/4.0",
            "gml": "http://www.opengis.net/gml/3.2"
        }

        # Comprobar si el Catastro ha devuelto un error
        if raiz.tag.endswith("ExceptionReport"):

            motivo = raiz.findtext(
                ".//{http://www.opengis.net/ows/1.1}ExceptionText"
            )

            motivo = motivo or "Error desconocido del Catastro"

            motivo_normalizado = motivo.lower()

            # El Catastro no ha encontrado parcelas
            if (
                "no records found" in motivo_normalizado
                or "no records founded" in motivo_normalizado
            ):
                return None

            # Cualquier otro error se considera un fallo
            raise RuntimeError(
                f"Respuesta del Catastro: {motivo}"
            )

        # Comprobar que la respuesta es un FeatureCollection
        if not raiz.tag.endswith("FeatureCollection"):
            raise RuntimeError(
                "El Catastro ha devuelto un XML con formato inesperado"
            )

        parcelas = []

        # Recorrer las parcelas encontradas
        for elemento in raiz.findall("wfs:member", namespaces):

            parcela = elemento.find("cp:CadastralParcel", namespaces)

            if parcela is None:
                continue

            # Obtener referencia catastral
            referencia = parcela.findtext(
                "cp:nationalCadastralReference",
                namespaces=namespaces
            )

            # Obtener superficie catastral
            superficie = parcela.findtext(
                "cp:areaValue",
                namespaces=namespaces
            )

            # Obtener los PolygonPatch de la geometria
            poligonos = []

            for patch in parcela.findall(
                ".//gml:PolygonPatch",
                namespaces
            ):

                # Obtener el anillo exterior
                exterior = patch.find("gml:exterior", namespaces)

                if exterior is None:
                    continue

                pos_list = exterior.find(".//gml:posList", namespaces)

                if pos_list is None or not pos_list.text:
                    continue

                coordenadas = list(map(float, pos_list.text.split()))

                puntos = [
                    (coordenadas[i + 1], coordenadas[i])
                    for i in range(0, len(coordenadas), 2)
                ]

                # Obtener los anillos interiores (huecos)
                huecos = []

                for interior in patch.findall("gml:interior", namespaces):

                    pos_hueco = interior.find(".//gml:posList", namespaces)

                    if pos_hueco is not None and pos_hueco.text:

                        coords_hueco = list(map(float, pos_hueco.text.split()))

                        puntos_hueco = [
                            (coords_hueco[i + 1], coords_hueco[i])
                            for i in range(0, len(coords_hueco), 2)
                        ]

                        huecos.append(puntos_hueco)

                poligonos.append(Polygon(puntos, holes=huecos))

            # Comprobar que todas las geometrías son válidas
            for poligono in poligonos:

                if not poligono.is_valid:
                    raise RuntimeError(
                        f"La geometria de la parcela {referencia} no es valida"
                    )

                if poligono.area <= 0:
                    raise RuntimeError(
                        f"La parcela {referencia} tiene superficie nula"
                    )

            # Construir Polygon o MultiPolygon
            if len(poligonos) == 1:
                geometria = poligonos[0]
            else:
                geometria = MultiPolygon(poligonos)

            parcelas.append({
                "refcat": referencia,
                "superficie_catastro_m2": float(superficie),
                "geometria": geometria,
                "crs": "EPSG:4258"
            })

        return parcelas

    except ET.ParseError as error:
        raise RuntimeError(f"XML del Catastro no válido: {error}")

# Transformar geometria de una parcela a un CRS metrico
def transformar_parcela(geometria, crs_origen, crs_destino):

    transformador = Transformer.from_crs(
        crs_origen,
        crs_destino,
        always_xy=True
    )

    geometria_transformada = transform(
        transformador.transform,
        geometria
    )

    return geometria_transformada