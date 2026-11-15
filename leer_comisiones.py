
import os
from io import BytesIO

import pandas as pd
from azure.storage.blob import BlobClient

CUENTA = "stdataopscomisiones2026"
CONTENEDOR = "dataops-comisiones"
ARCHIVO_CSV = "ComisionEmpleados_V1_202610.csv"


def obtener_comisiones():
    sas = os.getenv("AZURE_BLOB_SAS", "").lstrip("?")

    if not sas:
        raise RuntimeError(
            "Falta configurar la variable AZURE_BLOB_SAS"
        )

    url = (
        f"https://{CUENTA}.blob.core.windows.net/"
        f"{CONTENEDOR}/{ARCHIVO_CSV}?{sas}"
    )

    cliente = BlobClient.from_blob_url(url)

    print("Descargando CSV de comisiones desde Azure...")

    contenido = cliente.download_blob().readall()

    df = pd.read_csv(
        BytesIO(contenido),
        sep=";",
        encoding="utf-8-sig"
    )

    print(f"CSV descargado correctamente: {len(df)} registros")

    return df


if __name__ == "__main__":
    df = obtener_comisiones()

    print("\nLECTURA DE COMISIONES")
    print("-" * 50)
    print(f"Total de registros: {len(df)}")
    print(f"Columnas: {list(df.columns)}")

    print("\nPrimeras 5 comisiones:")
    print(df.head().to_string(index=False))

    print("\nIDs duplicados:")
    print(df["empleado_id"].duplicated().sum())

    print("\nValores nulos por columna:")
    print(df.isnull().sum())
