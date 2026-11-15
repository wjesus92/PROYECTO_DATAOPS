
import os
from io import BytesIO

import pandas as pd
from azure.storage.blob import BlobClient

CUENTA = "stdataopscomisiones2026"
ARCHIVO = "empleados_comisiones_202610.parquet"

CONTENEDORES = {
    "DEV": "dataops-dev",
    "QAS": "dataops-qas",
    "PRD": "dataops-prd"
}


def main():
    entorno = os.getenv("DATAOPS_ENTORNO", "").upper()

    if entorno not in CONTENEDORES:
        raise ValueError("Entorno no válido: usa DEV, QAS o PRD")

    sas = os.getenv("AZURE_BLOB_SAS", "").lstrip("?")

    if not sas:
        raise RuntimeError("Falta AZURE_BLOB_SAS")

    contenedor = CONTENEDORES[entorno]

    url = (
        f"https://{CUENTA}.blob.core.windows.net/"
        f"{contenedor}/{ARCHIVO}?{sas}"
    )

    cliente = BlobClient.from_blob_url(url)
    contenido = cliente.download_blob().readall()
    df = pd.read_parquet(BytesIO(contenido))

    columnas = {
        "empleado_id",
        "mnt_salario",
        "comision",
        "salario_total"
    }

    assert not df.empty, "El Parquet está vacío"
    assert columnas.issubset(df.columns), "Faltan columnas"
    assert df["empleado_id"].is_unique, "Hay empleados duplicados"
    assert df["salario_total"].notna().all(), "Hay salarios nulos"

    calculado = (
        pd.to_numeric(df["mnt_salario"])
        + pd.to_numeric(df["comision"])
    ).round(2)

    real = pd.to_numeric(df["salario_total"]).round(2)

    assert (calculado == real).all(), "Error en salario_total"

    print(f"Entorno validado: {entorno}")
    print(f"Contenedor: {contenedor}")
    print(f"Empleados procesados: {len(df)}")
    print(f"Total consolidado: {real.sum():,.2f}")
    print("Validación del Parquet en Azure: CORRECTA")


if __name__ == "__main__":
    main()
