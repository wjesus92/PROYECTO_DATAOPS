
# Proyecto DataOps - Comisiones de Empleados

## Objetivo
Implementar un proceso ETL para integrar empleados de PostgreSQL
con comisiones de un archivo CSV, calcular el salario total y
generar un archivo Parquet.

## Tecnologías
- Python
- PostgreSQL
- Pandas
- PyArrow
- Pytest
- Git / GitHub
- Jenkins (pendiente de implementación)
- Azure Blob Storage / Data Lake (pendiente)

## Flujo ETL
1. Extraer empleados de PostgreSQL.
2. Leer el archivo CSV de comisiones.
3. Unir ambas fuentes mediante empleado_id.
4. Asignar comisión cero a empleados sin coincidencia.
5. Calcular salario_total = mnt_salario + comision.
6. Validar los resultados.
7. Generar un archivo Parquet.

## Resultados de la ejecución local
- Empleados PostgreSQL: 48
- Registros CSV: 34
- Empleados con comisión: 33
- Empleados sin comisión: 15
- Salarios base: 138043.40
- Comisiones aplicadas: 342000.00
- Total consolidado: 480043.40
- Pruebas automatizadas: 8 aprobadas

## Observaciones
- El empleado_id 4 del CSV no aparece en PostgreSQL.
- Existen diferencias de nombres entre ambas fuentes.
- Los importes se concilian matemáticamente.
- La correspondencia de identidades y las reglas de topes
  de comisión requieren validación adicional.

## Instalación
Crear un entorno virtual e instalar las dependencias:

    python -m venv .venv
    python -m pip install -r requirements.txt

Configurar las variables de conexión usando .env.example
como referencia, sin publicar credenciales.

## Ejecución
    python etl_comisiones.py

## Pruebas
    python -m pytest tests/ -v

## Próximas etapas
- Integración con Azure Blob Storage y Data Lake.
- Implementación de Jenkins CI/CD.
- Despliegues DEV, TEST y PROD.
- Evidencias e informe final.
