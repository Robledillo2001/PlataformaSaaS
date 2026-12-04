
import pytest

from geometrias import (
    validar_geometria,
    calcular_superficie_ha
)


def test_validar_poligono_correcto():
    geometria = (
        "POLYGON (("
        "577778.48 4455865.50,"
        "578228.48 4455865.50,"
        "578228.48 4456065.50,"
        "577778.48 4456065.50,"
        "577778.48 4455865.50"
        "))"
    )

    resultado = validar_geometria(geometria)

    assert resultado.is_valid
    assert resultado.geom_type == "Polygon"


def test_rechazar_geometria_invalida():
    geometria = (
        "POLYGON (("
        "578000 4456000,"
        "578300 4456300,"
        "578300 4456000,"
        "578000 4456300,"
        "578000 4456000"
        "))"
    )

    with pytest.raises(ValueError):
        validar_geometria(geometria)


def test_rechazar_geometria_no_poligonal():
    geometria = "POINT (10 20)"

    with pytest.raises(ValueError):
        validar_geometria(geometria)


def test_calcular_superficie_positiva():
    geometria = (
        "POLYGON (("
        "577778.48 4455865.50,"
        "578228.48 4455865.50,"
        "578228.48 4456065.50,"
        "577778.48 4456065.50,"
        "577778.48 4455865.50"
        "))"
    )

    poligono = validar_geometria(geometria)

    superficie = calcular_superficie_ha(
        poligono,
        "EPSG:23030"
    )

    assert superficie > 0
    assert superficie == pytest.approx(9.0, rel=0.01)
