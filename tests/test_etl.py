
from pathlib import Path

import pandas as pd
import pytest

ARCHIVO = Path("salidas/empleados_comisiones_202610.parquet")


@pytest.fixture(scope="module")
def datos():
    assert ARCHIVO.exists(), "No existe el archivo Parquet"
    return pd.read_parquet(ARCHIVO)


def test_parquet_no_vacio(datos):
    assert not datos.empty


def test_columnas_requeridas(datos):
    columnas = {
        "empleado_id",
        "mnt_salario",
        "comision",
        "salario_total"
    }
    assert columnas.issubset(datos.columns)


def test_empleados_sin_duplicados(datos):
    assert datos["empleado_id"].is_unique


def test_sin_salarios_nulos(datos):
    assert datos["salario_total"].notna().all()


def test_calculo_salario_total(datos):
    esperado = datos["mnt_salario"] + datos["comision"]
    diferencia = (datos["salario_total"] - esperado).abs()
    assert (diferencia < 0.01).all()


def test_comisiones_no_negativas(datos):
    assert (datos["comision"] >= 0).all()


def test_total_empleados(datos):
    assert len(datos) == 48


def test_conciliacion_totales(datos):
    esperado = (
        datos["mnt_salario"].sum()
        + datos["comision"].sum()
    )
    obtenido = datos["salario_total"].sum()
    assert abs(obtenido - esperado) < 0.01
