
import os
import pandas as pd
import psycopg2
from dotenv import load_dotenv

load_dotenv()

conexion = psycopg2.connect(
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    dbname=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD")
)

try:
    consulta = """
        SELECT
            empleado_id,
            tip_documento,
            num_documento,
            nom_empleado,
            ape_empleado,
            cod_cargo,
            cod_departamento,
            mnt_salario,
            mnt_tope_comision
        FROM rrhh.empleado
        ORDER BY empleado_id
    """

    with conexion.cursor() as cursor:
        cursor.execute(consulta)
        columnas = [col[0] for col in cursor.description]
        registros = cursor.fetchall()

    df = pd.DataFrame(registros, columns=columnas)

    print("\nEXTRACCION DE EMPLEADOS")
    print("-" * 50)
    print(f"Total de empleados: {len(df)}")
    print(f"Columnas: {list(df.columns)}")
    print("\nPrimeros 5 empleados:")
    print(df.head().to_string(index=False))

finally:
    conexion.close()

