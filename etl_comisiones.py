
import os
from decimal import Decimal

import pandas as pd
import psycopg2
from dotenv import load_dotenv

load_dotenv()

# 1. EXTRAER EMPLEADOS DESDE POSTGRESQL
conexion = psycopg2.connect(
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    dbname=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    connect_timeout=10
)

try:
    with conexion.cursor() as cursor:
        cursor.execute("""
            SELECT empleado_id, nom_empleado, ape_empleado,
                   mnt_salario, mnt_tope_comision
            FROM rrhh.empleado
            ORDER BY empleado_id
        """)
        columnas = [col[0] for col in cursor.description]
        empleados = pd.DataFrame(cursor.fetchall(), columns=columnas)
finally:
    conexion.close()

# 2. LEER COMISIONES DESDE CSV
comisiones = pd.read_csv(
    "ComisionEmpleados_V1_202610.csv",
    sep=";",
    encoding="utf-8-sig"
)

comisiones = comisiones.rename(columns={
    "Nombre y Apellido": "nombre_csv",
    "Comisión": "comision"
})

# 3. VALIDAR CLAVES
assert empleados["empleado_id"].is_unique, "IDs duplicados en PostgreSQL"
assert comisiones["empleado_id"].is_unique, "IDs duplicados en CSV"

# 4. UNIR AMBAS FUENTES
resultado = empleados.merge(
    comisiones,
    on="empleado_id",
    how="left",
    validate="one_to_one",
    indicator=True
)

# 5. PREPARAR IMPORTES
resultado["mnt_salario"] = pd.to_numeric(
    resultado["mnt_salario"], errors="raise"
)

resultado["comision"] = pd.to_numeric(
    resultado["comision"], errors="raise"
).fillna(0)

# 6. CALCULAR SALARIO TOTAL
# Fórmula solicitada por el profesor:
# salario_total = salario + comision
resultado["salario_total"] = (
    resultado["mnt_salario"] + resultado["comision"]
).round(2)

# 7. VALIDACIONES
sin_comision = (resultado["_merge"] == "left_only").sum()
con_comision = (resultado["_merge"] == "both").sum()

# Identificar comisiones sin empleado en PostgreSQL
sin_coincidencia = comisiones[
    ~comisiones["empleado_id"].isin(empleados["empleado_id"])
]

print("\nCOMISIONES SIN COINCIDENCIA EN POSTGRESQL")
print("-" * 55)
print(sin_coincidencia.to_string(index=False))

# Verificar que la suma del salario total sea correcta
total_salarios = resultado["mnt_salario"].sum()
total_comisiones = resultado["comision"].sum()
total_consolidado = resultado["salario_total"].sum()

print("\nVALIDACION DE TOTALES")
print("-" * 55)
print(f"Total salarios base: {total_salarios:,.2f}")
print(f"Total comisiones aplicadas: {total_comisiones:,.2f}")
print(f"Total consolidado: {total_consolidado:,.2f}")

assert round(total_salarios + total_comisiones, 2) == round(
    total_consolidado, 2
), "Error en la conciliacion de salarios y comisiones"

print("Validacion de totales: CORRECTA")


assert len(resultado) == len(empleados), "Se perdieron empleados"
assert resultado["salario_total"].notna().all(), "Salarios nulos"

# 8. MOSTRAR RESULTADOS
print("\nRESULTADO DEL ETL DATAOPS")
print("-" * 55)
print(f"Empleados PostgreSQL: {len(empleados)}")
print(f"Registros CSV: {len(comisiones)}")
print(f"Empleados con comision: {con_comision}")
print(f"Empleados sin comision: {sin_comision}")

print("\nPrimeros 10 resultados:")
print(resultado[
    ["empleado_id", "nom_empleado", "ape_empleado",
     "mnt_salario", "comision", "salario_total"]
].head(10).to_string(index=False))

print("\nTOTAL SALARIOS:")
print(resultado["salario_total"].sum())

# 9. GENERAR ARCHIVO PARQUET
os.makedirs("salidas", exist_ok=True)

resultado.drop(columns=["_merge"]).to_parquet(
    "salidas/empleados_comisiones_202610.parquet",
    index=False
)

print("\nArchivo Parquet generado correctamente.")
