
import os

import psycopg2
from dotenv import load_dotenv

load_dotenv()

try:
    conexion = psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        connect_timeout=10
    )

    with conexion.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM rrhh.empleado;")
        cantidad = cursor.fetchone()[0]

    print("Conexion exitosa a PostgreSQL")
    print(f"Total de empleados: {cantidad}")

    conexion.close()

except Exception as error:
    print("Error al conectar con PostgreSQL")
    print(f"Tipo de error: {type(error).__name__}")
    print("Revisa las credenciales y la conexion al servidor.")

