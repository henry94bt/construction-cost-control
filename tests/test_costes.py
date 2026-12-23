import sys
from pathlib import Path

import pandas as pd
import pytest

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))

import analisis  # noqa: E402
import crear_datos  # noqa: E402


def obra(nombre, presupuesto, avance, gasto, isla="Tenerife"):
    return dict(obra=nombre, isla=isla, tipo="Reforma", estado="En curso", presupuesto=presupuesto, avance=avance, gasto=gasto)


def test_una_obra_a_medias_no_es_un_ahorro():
    """Va por la mitad y lleva gastado el 60 %: acabará un 20 % por encima."""
    con = analisis.conectar(pd.DataFrame([obra("A", 100_000, 0.5, 60_000)]))
    fila = analisis.alertas(con).iloc[0]
    assert fila.coste_previsto == pytest.approx(120_000)
    assert fila.desvio_pct == pytest.approx(20)


def test_el_umbral_es_estricto_y_ordena_por_dinero():
    datos = [obra("Justa", 100_000, 1, 115_000), obra("Pequeña", 100_000, 1, 150_000), obra("Grande", 1_000_000, 1, 1_200_000)]
    con = analisis.conectar(pd.DataFrame(datos))
    assert analisis.alertas(con, 15).obra.tolist() == ["Grande", "Pequeña"]


def test_el_desvio_por_isla_pesa_por_presupuesto():
    con = analisis.conectar(pd.DataFrame([obra("A", 900_000, 1, 900_000), obra("B", 100_000, 1, 200_000)]))
    assert analisis.por_isla(con).desvio_pct.iloc[0] == pytest.approx(10)  # la media simple daría 50


def test_una_obra_sin_empezar_no_rompe_el_calculo():
    con = analisis.conectar(pd.DataFrame([obra("A", 100_000, 0, 0), obra("B", 100_000, 1, 100_000)]))
    assert analisis.por_isla(con).obras.iloc[0] == 1


def test_el_csv_publicado_sale_del_generador():
    pd.testing.assert_frame_equal(pd.read_csv(RAIZ / "data" / "obras.csv"), crear_datos.generar())
