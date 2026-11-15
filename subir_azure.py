
import os
from pathlib import Path
from azure.storage.blob import BlobClient

CUENTA = "stdataopscomisiones2026"
CONTENEDOR = "dataops-comisiones"
ARCHIVO = Path("salidas/empleados_comisiones_202610.parquet")

def main():
    if not ARCHIVO.is_file():
        raise FileNotFoundError(f"No existe el archivo: {ARCHIVO}")

    sas = os.environ["AZURE_BLOB_SAS"].lstrip("?")
    url = (
        f"https://{CUENTA}.blob.core.windows.net/"
        f"{CONTENEDOR}/{ARCHIVO.name}?{sas}"
    )

    cliente = BlobClient.from_blob_url(url)

    with ARCHIVO.open("rb") as archivo:
        cliente.upload_blob(archivo, overwrite=True)

    print(f"Archivo publicado en Azure: {ARCHIVO.name}")

if __name__ == "__main__":
    main()
