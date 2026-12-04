
import pytest
import requests

from unittest.mock import MagicMock, patch

from catastro import consultar_catastro, interpretar_respuesta_xml


# ============================================================
# RESPUESTAS XML DE PRUEBA
# ============================================================

XML_PARCELA = """<?xml version="1.0" encoding="UTF-8"?>
<wfs:FeatureCollection
    xmlns:wfs="http://www.opengis.net/wfs/2.0"
    xmlns:cp="http://inspire.ec.europa.eu/schemas/cp/4.0"
    xmlns:gml="http://www.opengis.net/gml/3.2">

    <wfs:member>
        <cp:CadastralParcel>
            <cp:nationalCadastralReference>16255A50900025</cp:nationalCadastralReference>
            <cp:areaValue uom="m2">1000</cp:areaValue>

            <cp:geometry>
                <gml:Surface>
                    <gml:patches>
                        <gml:PolygonPatch>
                            <gml:exterior>
                                <gml:LinearRing>
                                    <gml:posList>
                                        40 -3
                                        40 -2.999
                                        40.001 -2.999
                                        40.001 -3
                                        40 -3
                                    </gml:posList>
                                </gml:LinearRing>
                            </gml:exterior>
                        </gml:PolygonPatch>
                    </gml:patches>
                </gml:Surface>
            </cp:geometry>
        </cp:CadastralParcel>
    </wfs:member>

</wfs:FeatureCollection>
"""


XML_SIN_PARCELAS = """<?xml version="1.0" encoding="UTF-8"?>
<wfs:FeatureCollection
    xmlns:wfs="http://www.opengis.net/wfs/2.0">
</wfs:FeatureCollection>
"""


XML_SIN_REGISTROS = """<?xml version="1.0" encoding="UTF-8"?>
<ows:ExceptionReport
    xmlns:ows="http://www.opengis.net/ows/1.1">
    <ows:Exception>
        <ows:ExceptionText>No records found</ows:ExceptionText>
    </ows:Exception>
</ows:ExceptionReport>
"""


XML_ERROR = """<?xml version="1.0" encoding="UTF-8"?>
<ows:ExceptionReport
    xmlns:ows="http://www.opengis.net/ows/1.1">
    <ows:Exception>
        <ows:ExceptionText>Internal server error</ows:ExceptionText>
    </ows:Exception>
</ows:ExceptionReport>
"""


# ============================================================
# INTERPRETAR RESPUESTAS XML
# ============================================================

def test_interpretar_parcela_correctamente():

    parcelas = interpretar_respuesta_xml(XML_PARCELA)

    assert len(parcelas) == 1

    parcela = parcelas[0]

    assert parcela["refcat"] == "16255A50900025"
    assert parcela["superficie_catastro_m2"] == 1000
    assert parcela["crs"] == "EPSG:4258"
    assert parcela["geometria"].geom_type == "Polygon"
    assert parcela["geometria"].is_valid


def test_interpretar_feature_collection_vacio():

    parcelas = interpretar_respuesta_xml(XML_SIN_PARCELAS)

    assert parcelas == []


def test_interpretar_catastro_sin_registros():

    parcelas = interpretar_respuesta_xml(XML_SIN_REGISTROS)

    assert parcelas is None


def test_interpretar_error_catastro():

    with pytest.raises(RuntimeError, match="Internal server error"):

        interpretar_respuesta_xml(XML_ERROR)


def test_rechazar_xml_incorrecto():

    with pytest.raises(RuntimeError, match="XML del Catastro no válido"):

        interpretar_respuesta_xml("<xml incorrecto")


# ============================================================
# CONSULTAR SERVICIO WFS
# ============================================================

def test_consultar_catastro_correctamente():

    respuesta_mock = MagicMock()

    respuesta_mock.text = XML_PARCELA

    with patch(
        "catastro.requests.get",
        return_value=respuesta_mock
    ) as peticion_mock:

        resultado = consultar_catastro(
            (-3.0, 40.0, -2.9, 40.1)
        )

    assert resultado == XML_PARCELA

    peticion_mock.assert_called_once()

    argumentos = peticion_mock.call_args

    assert argumentos.kwargs["timeout"] == 30
    assert argumentos.kwargs["params"]["service"] == "WFS"
    assert argumentos.kwargs["params"]["request"] == "GetFeature"


def test_consultar_catastro_timeout():

    with patch(
        "catastro.requests.get",
        side_effect=requests.exceptions.Timeout
    ):

        with pytest.raises(
            RuntimeError,
            match="tiempo de espera"
        ):

            consultar_catastro(
                (-3.0, 40.0, -2.9, 40.1)
            )
