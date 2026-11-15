# Proyecto DataOps — Comisiones de Empleados (octubre de 2026)

## 1. Objetivo

Implementar y automatizar un proceso ETL que integre información de empleados almacenada en PostgreSQL con un archivo CSV de comisiones, calcule el salario total por empleado y genere un archivo Parquet. El flujo se versiona con Git/GitHub, se ejecuta y valida mediante Jenkins y publica el resultado en Azure Blob Storage.

**Repositorio:** https://github.com/wjesus92/PROYECTO_DATAOPS (privado; requiere autorización para acceder).

## 2. Arquitectura y flujo

```text
PostgreSQL (rrhh.empleado) ──┐
                             ├─> Python / pandas (etl_comisiones.py)
CSV de comisiones ───────────┘       │
                                     ├─> Conciliaciones y controles
                                     └─> salidas/empleados_comisiones_202610.parquet
                                                │
GitHub (main) ──> Jenkins (Jenkinsfile) ─────────┤
                   ├─ Preparar dependencias     ├─> Pytest: 8 pruebas
                   ├─ Ejecutar ETL              └─> subir_azure.py
                   ├─ Pruebas automatizadas             │
                   └─ Publicar Parquet en Azure ────────┘
                                                        ▼
                                      Azure Blob Storage / dataops-comisiones
```

El código implementa un ETL en Python; **no utiliza Azure Data Factory**. El origen CSV se proporciona al trabajo de Jenkins mediante una credencial de archivo; **no se extrae desde Azure Blob Storage** en la implementación actual.

## 3. Tecnologías

- Python, pandas y PyArrow: transformación y salida Parquet.
- PostgreSQL y psycopg2: consulta de empleados.
- python-dotenv: configuración de conexión local.
- Pytest: pruebas automáticas.
- Git y GitHub: control de versiones.
- Jenkins Pipeline: integración y ejecución automatizada en Windows.
- Azure Blob Storage (`azure-storage-blob`): publicación del Parquet mediante SAS.

## 4. Estructura del repositorio

```text
PROYECTO_DATAOPS/
├── etl_comisiones.py         # Extracción, transformación, conciliación y Parquet
├── extraer_empleados.py      # Utilidad de extracción de empleados
├── leer_comisiones.py        # Utilidad de lectura del CSV
├── probar_conexion.py        # Verificación de conexión PostgreSQL
├── subir_azure.py            # Carga del Parquet a Azure Blob Storage
├── Jenkinsfile               # Pipeline CI/CD de Jenkins
├── tests/
│   └── test_etl.py           # Ocho pruebas automatizadas
├── requirements.txt          # Dependencias Python
├── .env.example              # Plantilla sin secretos
├── .gitignore                # Exclusiones de Git
└── README.md
```

Los archivos `.env`, `ComisionEmpleados_V1_202610.csv`, `.venv/` y `salidas/` son locales o generados y están excluidos del control de versiones. No se deben publicar credenciales ni tokens.

## 5. Lógica del ETL

1. Consultar `rrhh.empleado` en PostgreSQL: `empleado_id`, nombres, apellidos, salario base y tope de comisión.
2. Leer `ComisionEmpleados_V1_202610.csv` (separador `;`, codificación UTF-8 con BOM).
3. Comprobar unicidad de `empleado_id` en ambas fuentes.
4. Hacer una combinación izquierda (`left join`) por `empleado_id`, conservando todos los empleados de PostgreSQL.
5. Asignar comisión cero a empleados sin coincidencia en el CSV.
6. Calcular `salario_total = mnt_salario + comision`, redondeado a dos decimales.
7. Conciliar salarios, comisiones y total; verificar cantidad de empleados y valores no nulos.
8. Guardar `salidas/empleados_comisiones_202610.parquet`.

El campo `mnt_tope_comision` se consulta, pero **no se aplica como límite al cálculo**; se utiliza la suma directa solicitada en el ejercicio.

## 6. Resultados validados

| Indicador | Resultado |
|---|---:|
| Empleados de PostgreSQL | 48 |
| Registros del CSV | 34 |
| Empleados con comisión aplicada | 33 |
| Empleados sin comisión aplicada | 15 |
| Salarios base | S/ 138,043.40 |
| Comisiones aplicadas | S/ 342,000.00 |
| Total consolidado | **S/ 480,043.40** |
| Pruebas Pytest | **8 aprobadas** |

Conciliación: **S/ 138,043.40 + S/ 342,000.00 = S/ 480,043.40**.

### Hallazgos de calidad de datos

- El `empleado_id` 4 del CSV no aparece en PostgreSQL; su comisión de S/ 12,000 no se incluye entre las comisiones aplicadas.
- Se detectaron diferencias de nombres entre fuentes para ciertos identificadores; requieren verificación de identidad.
- Los topes de comisión no se aplicaron porque la fórmula implementada fue la suma directa de salario y comisión.
- La conciliación numérica es correcta, pero no sustituye la validación funcional de las identidades y reglas de negocio.

## 7. Requisitos y ejecución local (Windows)

Requisitos: Python compatible con las dependencias, Git, acceso a la base PostgreSQL, archivo CSV autorizado y permisos para crear archivos en la carpeta del proyecto.

Desde PowerShell, dentro de `PROYECTO_DATAOPS`:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Editar `.env` **solo en el equipo local** con los valores autorizados:

```dotenv
DB_HOST=
DB_PORT=5432
DB_NAME=
DB_USER=
DB_PASSWORD=
```

Colocar el archivo `ComisionEmpleados_V1_202610.csv` en la raíz del proyecto y ejecutar:

```powershell
.\.venv\Scripts\python.exe etl_comisiones.py
.\.venv\Scripts\python.exe -m pytest tests/ -v
```

El resultado queda en `salidas/empleados_comisiones_202610.parquet`. No ejecutar `subir_azure.py` sin una credencial SAS válida y autorizada.

## 8. Jenkins: configuración y ejecución

El `Jenkinsfile` define estas etapas:

1. **Verificar entorno:** comprobar Python y Git.
2. **Preparar dependencias:** crear `.venv` si falta e instalar `requirements.txt`.
3. **Ejecutar ETL:** recuperar el archivo `.env` y el CSV desde credenciales de Jenkins y ejecutar el ETL.
4. **Pruebas automatizadas:** ejecutar `pytest tests/ -v`.
5. **Publicar Parquet en Azure:** ejecutar `subir_azure.py` con un token SAS almacenado en Jenkins.
6. **Post Actions:** eliminar del workspace los archivos `.env` y CSV copiados durante el trabajo, y registrar el resultado.

### Configuración del trabajo

- Crear un trabajo de tipo **Pipeline** en Jenkins.
- Elegir **Pipeline script from SCM**, SCM **Git**.
- URL: `https://github.com/wjesus92/PROYECTO_DATAOPS.git`.
- Rama: `*/main`.
- Ruta del script: `Jenkinsfile`.
- Configurar acceso al repositorio privado con una credencial de GitHub autorizada.

### Credenciales requeridas

| ID de Jenkins | Tipo | Finalidad |
|---|---|---|
| `github-dataops-token` | Usuario/contraseña o credencial compatible con Git | Acceso al repositorio privado |
| `dataops-env` | Secret file | Archivo `.env` con configuración PostgreSQL |
| `dataops-comisiones-csv` | Secret file | CSV de comisiones autorizado |
| `azure-blob-sas` | Secret text | Token SAS para escribir el blob |

**Seguridad:** no escribir valores de credenciales en Git, en el README, en capturas ni en el informe. Los SAS tienen vencimiento y permisos limitados; renovar y actualizar la credencial de Jenkins cuando corresponda. Los archivos copiados al workspace se eliminan al finalizar, pero esto no reemplaza el control de acceso al agente Jenkins.

**Dependencia del entorno:** el `Jenkinsfile` actual utiliza una ruta absoluta a Python instalada en Windows (`PYTHON_EXE`). Para ejecutarlo en otra computadora o agente, se debe ajustar esa ruta y comprobar los permisos de la cuenta que ejecuta Jenkins.

## 9. Azure Blob Storage

El script `subir_azure.py` publica el archivo Parquet en:

- **Cuenta de almacenamiento:** `stdataopscomisiones2026`.
- **Contenedor privado:** `dataops-comisiones`.
- **Blob:** `empleados_comisiones_202610.parquet`.

El script usa la variable de entorno `AZURE_BLOB_SAS` suministrada por Jenkins. La carga utiliza `BlobClient.upload_blob(..., overwrite=True)`, por lo que una nueva ejecución puede reemplazar el blob existente.

La publicación se verificó mediante capturas del portal de Azure. El almacenamiento implementado es **Azure Blob Storage**; no se ha demostrado habilitación de espacio de nombres jerárquico de Azure Data Lake Storage Gen2.

## 10. Pruebas automatizadas

El archivo `tests/test_etl.py` contiene ocho pruebas:

1. Parquet no vacío.
2. Columnas requeridas.
3. Empleados sin identificadores duplicados.
4. Salarios sin valores nulos.
5. Cálculo de `salario_total`.
6. Comisiones no negativas.
7. Cantidad esperada de empleados.
8. Conciliación de totales.

En el registro de Jenkins compartido para la ejecución del ETL se observaron **8 pruebas aprobadas**. Las pruebas comprueban el Parquet producido; no sustituyen una verificación independiente de reglas de negocio.

## 11. Evidencias para el informe final

Adjuntar al informe o carpeta de evidencias:

- Captura del repositorio GitHub y archivos principales.
- Captura del Jenkinsfile o vista de etapas de Jenkins.
- Registro **Console Output** con ejecución exitosa del ETL y totales.
- Registro Pytest con **8 passed**.
- Registro de la etapa **Publicar Parquet en Azure** finalizada con éxito.
- Captura del portal Azure mostrando la cuenta, contenedor privado y archivo Parquet.
- Resumen de hallazgos y conciliación numérica.

Las capturas se conservan como evidencias separadas; no se incluyen imágenes en este README.

## 12. Conclusiones

El proyecto implementa un proceso ETL desarrollado en Python que integra información de empleados almacenada en PostgreSQL con un archivo CSV de comisiones, calcula la remuneración total y genera un archivo consolidado en formato Parquet.

El proceso se encuentra versionado en GitHub y automatizado mediante Jenkins, que ejecuta la instalación de dependencias, el procesamiento ETL, las pruebas automatizadas con Pytest y la publicación del archivo resultante en Azure Blob Storage.

Los resultados obtenidos fueron:

- **48 empleados procesados.**
- **33 empleados con comisiones aplicadas.**
- **15 empleados sin comisiones aplicadas.**
- **8 pruebas automatizadas aprobadas.**
- **S/ 480,043.40 de remuneración total consolidada.**

La implementación permite ejecutar y validar el procesamiento de manera reproducible, manteniendo el código fuente bajo control de versiones y utilizando credenciales administradas en Jenkins para acceder a los recursos necesarios.

Como resultado, se cuenta con un flujo automatizado de integración, transformación, validación y publicación de datos, aplicando conceptos de ETL, control de versiones e integración y entrega continuas (CI/CD).