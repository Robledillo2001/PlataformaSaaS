
from fastapi.testclient import TestClient
from unittest.mock import MagicMock, patch
from shapely import wkt

from main import app, procesar_catastro

client = TestClient(app)


# ============================================================
# DATOS Y FUNCIONES AUXILIARES
# ============================================================

GEOMETRIA = (
    "POLYGON (("
    "577778.48 4455865.50,"
    "578228.48 4455865.50,"
    "578228.48 4456065.50,"
    "577778.48 4456065.50,"
    "577778.48 4455865.50"
    "))"
)


def crear_conexion_mock():
    conexion = MagicMock()
    cursor = MagicMock()
    conexion.cursor.return_value.__enter__.return_value = cursor
    return conexion, cursor


# ============================================================
# GET /fincas
# ============================================================

def test_listar_fincas():

    conexion, cursor = crear_conexion_mock()

    cursor.fetchall.return_value = [
        (1, "Finca A", 13.6),
        (2, "Finca B", 5.2)
    ]

    with patch("main.obtener_conexion", return_value=conexion):
        respuesta = client.get("/fincas")

    assert respuesta.status_code == 200
    assert len(respuesta.json()) == 2
    assert respuesta.json()[0]["nombre"] == "Finca A"
    assert respuesta.json()[1]["superficie_ha"] == 5.2

    conexion.close.assert_called_once()


# ============================================================
# GET /fincas/{id}
# ============================================================

def test_consultar_finca_existente():

    conexion, cursor = crear_conexion_mock()

    cursor.fetchone.return_value = (
        1,
        "Finca prueba",
        13.6,
        "ok",
        None,
        "EPSG:23030",
        GEOMETRIA
    )

    cursor.fetchall.return_value = [
        (
            "16255A50900025",
            1.2,
            8.8,
            40.0,
            GEOMETRIA
        )
    ]

    with patch("main.obtener_conexion", return_value=conexion):
        respuesta = client.get("/fincas/1")

    datos = respuesta.json()

    assert respuesta.status_code == 200
    assert datos["nombre"] == "Finca prueba"
    assert datos["superficie_ha"] == 13.6
    assert datos["geojson"]["type"] == "Polygon"
    assert len(datos["parcelas"]) == 1
    assert datos["parcelas"][0]["refcat"] == "16255A50900025"
    assert datos["capas"][0]["estado"] == "ok"

    conexion.close.assert_called_once()


def test_finca_no_encontrada():

    conexion, cursor = crear_conexion_mock()
    cursor.fetchone.return_value = None

    with patch("main.obtener_conexion", return_value=conexion):
        respuesta = client.get("/fincas/999999")

    assert respuesta.status_code == 404
    assert respuesta.json()["detail"] == "Finca no encontrada"

    conexion.close.assert_called_once()


# ============================================================
# POST /fincas
# ============================================================

def test_crear_finca_correctamente():

    conexion, cursor = crear_conexion_mock()
    cursor.fetchone.return_value = (42,)

    datos = {
        "nombre": "Finca de prueba",
        "geometria": GEOMETRIA,
        "crs": "EPSG:23030"
    }

    with patch("main.obtener_conexion", return_value=conexion), \
         patch("main.procesar_catastro", return_value=(2, "ok")):

        respuesta = client.post("/fincas", json=datos)

    resultado = respuesta.json()

    assert respuesta.status_code == 200
    assert resultado["id"] == 42
    assert resultado["nombre"] == "Finca de prueba"
    assert resultado["parcelas_encontradas"] == 2
    assert resultado["capas"][0]["estado"] == "ok"

    conexion.commit.assert_called_once()
    conexion.close.assert_called_once()


def test_conservar_finca_si_catastro_falla():

    conexion, cursor = crear_conexion_mock()
    cursor.fetchone.return_value = (43,)

    datos = {
        "nombre": "Finca Catastro fallido",
        "geometria": GEOMETRIA,
        "crs": "EPSG:23030"
    }

    with patch("main.obtener_conexion", return_value=conexion), \
         patch(
             "main.procesar_catastro",
             side_effect=RuntimeError("Catastro no disponible")
         ), \
         patch("main.actualizar_estado_catastro") as actualizar_mock:

        respuesta = client.post("/fincas", json=datos)

    resultado = respuesta.json()

    assert respuesta.status_code == 200
    assert resultado["id"] == 43
    assert resultado["parcelas_encontradas"] == 0
    assert resultado["capas"][0]["estado"] == "fallida"
    assert resultado["capas"][0]["motivo"] == "Catastro no disponible"

    conexion.commit.assert_called_once()

    actualizar_mock.assert_called_once_with(
        43,
        "fallida",
        "Catastro no disponible"
    )


def test_crear_finca_sin_parcelas_catastro():

    conexion, cursor = crear_conexion_mock()
    cursor.fetchone.return_value = (44,)

    datos = {
        "nombre": "Finca sin parcelas",
        "geometria": GEOMETRIA,
        "crs": "EPSG:23030"
    }

    with patch("main.obtener_conexion", return_value=conexion), \
         patch("main.procesar_catastro", return_value=(0, "vacio")):

        respuesta = client.post("/fincas", json=datos)

    resultado = respuesta.json()

    assert respuesta.status_code == 200
    assert resultado["id"] == 44
    assert resultado["nombre"] == "Finca sin parcelas"
    assert resultado["parcelas_encontradas"] == 0
    assert resultado["capas"][0]["estado"] == "vacio"
    assert resultado["capas"][0]["motivo"] is None

    conexion.commit.assert_called_once()


def test_rechazar_geometria_invalida():

    geometria_invalida = (
        "POLYGON (("
        "578000 4456000,"
        "578300 4456300,"
        "578300 4456000,"
        "578000 4456300,"
        "578000 4456000"
        "))"
    )

    datos = {
        "nombre": "Finca inválida",
        "geometria": geometria_invalida,
        "crs": "EPSG:23030"
    }

    with patch("main.obtener_conexion") as conexion_mock:
        respuesta = client.post("/fincas", json=datos)

    assert respuesta.status_code == 400
    assert "geometria" in respuesta.json()["detail"].lower()

    conexion_mock.assert_not_called()


# ============================================================
# PROCESAMIENTO DE CATASTRO
# ============================================================

def test_procesar_catastro_sin_registros():

    geometria = wkt.loads(GEOMETRIA)

    with patch(
        "main.consultar_catastro",
        return_value="<xml>"
    ), patch(
        "main.interpretar_respuesta_xml",
        return_value=None
    ), patch(
        "main.actualizar_estado_catastro"
    ) as actualizar_mock:

        resultado = procesar_catastro(
            45,
            geometria,
            "EPSG:23030"
        )

    assert resultado == (0, "vacio")

    actualizar_mock.assert_called_once_with(
        45,
        "vacio",
        None
    )
