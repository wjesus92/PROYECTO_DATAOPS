
import pandas as pd

archivo = "ComisionEmpleados_V1_202610.csv"

df = pd.read_csv(
    archivo,
    sep=";",
    encoding="utf-8-sig"
)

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
