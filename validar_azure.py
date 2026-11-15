import os
from io import BytesIO
import pandas as pd
from azure.storage.blob import BlobClient

CUENTA = 'stdataopslake2026'
ARCHIVO = 'empleados_comisiones_202610.parquet'
CONTENEDORES = {'DEV': 'dataops-dev', 'QAS': 'dataops-qas', 'PRD': 'dataops-prd'}


def main():
    entorno = os.getenv('DATAOPS_ENTORNO', '').upper()
    if entorno not in CONTENEDORES:
        raise ValueError('DATAOPS_ENTORNO debe ser DEV, QAS o PRD')
    sas = os.getenv('AZURE_DATALAKE_SAS', '').lstrip('?')
    if not sas:
        raise RuntimeError('Falta AZURE_DATALAKE_SAS')
    contenedor = CONTENEDORES[entorno]
    url = f'https://{CUENTA}.blob.core.windows.net/{contenedor}/{ARCHIVO}?{sas}'
    cliente = BlobClient.from_blob_url(url)
    contenido = cliente.download_blob().readall()
    df = pd.read_parquet(BytesIO(contenido))
    columnas = {'empleado_id', 'mnt_salario', 'comision', 'salario_total'}
    if df.empty:
        raise AssertionError('El Parquet esta vacio')
    if not columnas.issubset(df.columns):
        raise AssertionError('Faltan columnas')
    if not df['empleado_id'].is_unique:
        raise AssertionError('Hay empleados duplicados')
    if not df['salario_total'].notna().all():
        raise AssertionError('Hay salarios nulos')
    calculado = (pd.to_numeric(df['mnt_salario']) + pd.to_numeric(df['comision'])).round(2)
    real = pd.to_numeric(df['salario_total']).round(2)
    if not (calculado == real).all():
        raise AssertionError('Error en salario_total')
    print(f'Cuenta Data Lake Gen2: {CUENTA}')
    print(f'Entorno validado: {entorno}')
    print(f'Contenedor: {contenedor}')
    print(f'Empleados procesados: {len(df)}')
    print(f'Total consolidado: {real.sum():,.2f}')
    print('Validacion del Parquet en Data Lake Gen2: CORRECTA')


if __name__ == '__main__':
    main()
