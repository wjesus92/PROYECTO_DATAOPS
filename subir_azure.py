
import os
from pathlib import Path
from azure.storage.blob import BlobClient

CUENTA = "stdataopscomisiones2026"
ARCHIVO = Path("salidas/empleados_comisiones_202610.parquet")

CONTENEDORES = {
    "DEV": "dataops-dev",
    "QAS": "dataops-qas",
    "PRD": "dataops-prd"
}


def main():
    entorno = os.getenv("DATAOPS_ENTORNO", "").upper()

    if entorno not in CONTENEDORES:
        raise ValueError(
            "Debes configurar DATAOPS_ENTORNO como DEV, QAS o PRD"
        )

    if not ARCHIVO.is_file():
        raise FileNotFoundError(
            f"No existe el archivo: {ARCHIVO}"
        )

    sas = os.getenv("AZURE_BLOB_SAS", "").lstrip("?")

    if not sas:
        raise RuntimeError("Falta la credencial AZURE_BLOB_SAS")

    contenedor = CONTENEDORES[entorno]

    url = (
        f"https://{CUENTA}.blob.core.windows.net/"
        f"{contenedor}/{ARCHIVO.name}?{sas}"
    )

    cliente = BlobClient.from_blob_url(url)

    with ARCHIVO.open("rb") as archivo:
        cliente.upload_blob(archivo, overwrite=True)

    print(f"Entorno: {entorno}")
    print(f"Contenedor: {contenedor}")
    print(f"Parquet publicado: {ARCHIVO.name}")


if __name__ == "__main__":
    main()
