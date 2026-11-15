# Proyecto DataOps — Comisiones de Empleados (octubre de 2026)

## 1. Objetivo

Implementar un flujo ETL en Python que integre la tabla `rrhh.empleado` de PostgreSQL y un CSV de comisiones almacenado en Azure Blob Storage, calcule el salario total por empleado y genere un archivo Parquet. El código se versiona en GitHub y se ejecuta con Jenkins, que realiza pruebas automatizadas y publica el resultado en los entornos lógicos DEV, QAS y PRD.

**Repositorio:** https://github.com/wjesus92/PROYECTO_DATAOPS (privado; requiere acceso autorizado).

**Modalidad elegida:** script Python, alternativa permitida por el enunciado. No se utiliza Azure Data Factory.

## 2. Arquitectura implementada

```text
PostgreSQL (rrhh.empleado) ---------------------┐
                                                ├──> Python / pandas (etl_comisiones.py)
Azure Blob Storage                              │      ├── controles de calidad y conciliación
  dataops-comisiones/                           │      └── salidas/empleados_comisiones_202610.parquet
  ComisionEmpleados_V1_202610.csv --------------┘                       │
                                                                        ▼
GitHub (main) --> Jenkins (Jenkinsfile) --> CI: ETL + 8 pruebas Pytest
                                             │
                                             └──> CD: Azure Data Lake Storage Gen2
                                                    ├── dataops-dev  (DEV)
                                                    ├── dataops-qas  (QAS) --> validación
                                                    └── dataops-prd  (PRD) --> validación
```

Los entornos **DEV, QAS y PRD son contenedores separados dentro de la cuenta Azure Data Lake Storage Gen2** `stdataopslake2026`. La cuenta `stdataopscomisiones2026` se usa solo como origen del CSV. Esta implementación no equivale a tres suscripciones, tres cuentas de almacenamiento o tres infraestructuras Azure independientes.

## 3. Tecnologías

- Python, pandas y PyArrow: integración, transformación y escritura Parquet.
- PostgreSQL y psycopg2: extracción de datos de empleados.
- Azure Blob Storage `stdataopscomisiones2026` para lectura del CSV; Azure Data Lake Storage Gen2 con espacio de nombres jerárquico `stdataopslake2026` para publicación y comprobación del Parquet. Se utiliza la API Blob (`azure-storage-blob`) compatible con ADLS Gen2.
- Pytest: ocho pruebas automatizadas del resultado ETL.
- Git y GitHub: versionado y fuente del Jenkinsfile.
- Jenkins Pipeline sobre Windows: ejecución de CI y CD.
- `python-dotenv`: configuración local de conexión.

## 4. Estructura del repositorio

```text
PROYECTO_DATAOPS/
├── etl_comisiones.py       # ETL y generación del Parquet
├── extraer_empleados.py    # Utilidad de consulta PostgreSQL
├── leer_comisiones.py      # Lectura de comisiones
├── probar_conexion.py      # Comprobación de conexión
├── subir_azure.py          # Publicación del Parquet por entorno
├── validar_azure.py        # Validación del Parquet publicado en Azure
├── Jenkinsfile             # Pipeline CI/CD
├── tests/
│   └── test_etl.py         # Ocho pruebas Pytest
├── requirements.txt        # Dependencias
├── .env.example            # Plantilla sin secretos
├── .gitignore              # Exclusiones de archivos sensibles y generados
├── infra/                 # Plantilla ARM y parámetros de ejemplo (no desplegados)
└── README.md
```

El CSV de entrada, `.env`, `.venv/` y `salidas/` no deben subirse al repositorio. Revisar `.gitignore` antes de publicar cambios.

## 5. Reglas del ETL

1. Consultar empleados desde `rrhh.empleado` en PostgreSQL.
2. Descargar y leer `ComisionEmpleados_V1_202610.csv` desde Azure Blob Storage durante la ejecución automatizada.
3. Validar que `empleado_id` no tenga duplicados en ninguna fuente.
4. Combinar las fuentes con un `left join` por `empleado_id`, conservando todos los empleados de PostgreSQL.
5. Asignar comisión cero a los empleados sin coincidencia en el CSV.
6. Calcular `salario_total = mnt_salario + comision`, redondeado a dos decimales.
7. Validar cantidades, nulos y conciliación de importes.
8. Generar `salidas/empleados_comisiones_202610.parquet`.

**Alcance de la fórmula:** se utiliza la suma directa de salario y comisión. Aunque se consulta `mnt_tope_comision`, no se aplica un límite en el cálculo implementado. No se debe confundir esta lógica con una versión que aplique topes.

## 6. Resultados del periodo 202610

| Indicador | Resultado |
|---|---:|
| Empleados en PostgreSQL | 48 |
| Registros del CSV | 34 |
| Empleados con comisión aplicada | 33 |
| Empleados sin comisión aplicada | 15 |
| Salarios base | S/ 138,043.40 |
| Comisiones aplicadas | S/ 342,000.00 |
| **Total consolidado** | **S/ 480,043.40** |
| Pruebas Pytest | **8 de 8 aprobadas** |

**Conciliación:** S/ 138,043.40 + S/ 342,000.00 = S/ 480,043.40.

**Hallazgo:** el `empleado_id` 4 aparece en el CSV con una comisión de S/ 12,000, pero no existe en la tabla PostgreSQL consultada. Esa comisión no se suma al total aplicado. La conciliación matemática no sustituye la verificación funcional de identidad y reglas de negocio.

## 7. Configuración y ejecución local

**Requisitos:** Python, Git, acceso autorizado a PostgreSQL, acceso a Azure Blob Storage y las dependencias de `requirements.txt`.

Desde PowerShell, en la raíz del proyecto:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Configurar el archivo `.env` con `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER` y `DB_PASSWORD`, sin publicar las credenciales.

Configurar la variable de entorno `AZURE_BLOB_SAS` con un token SAS vigente que tenga permiso de lectura sobre el CSV almacenado en el contenedor `dataops-comisiones`.

**No es necesario descargar manualmente el CSV:** `leer_comisiones.py` lo obtiene directamente desde Azure Blob Storage durante la ejecución del ETL.

Ejecutar el procesamiento y las pruebas:

```powershell
.\.venv\Scripts\python.exe etl_comisiones.py
.\.venv\Scripts\python.exe -m pytest tests/ -v
```

El resultado se genera en `salidas/empleados_comisiones_202610.parquet`.

En Jenkins, el acceso a PostgreSQL y Azure se administra mediante las credenciales `dataops-env`, `azure-blob-sas` y `azure-datalake-sas`, sin incluir secretos en GitHub.

## 8. Configuración de Jenkins

Trabajo: `PIPELINE_DATAOPS_COMISIONES`.

- Tipo: **Pipeline**.
- Definición: **Pipeline script from SCM**.
- SCM: Git, repositorio `https://github.com/wjesus92/PROYECTO_DATAOPS.git`.
- Rama: `*/main`.
- Ruta del script: `Jenkinsfile`.
- Agente: Windows con Python y Git instalados. La ruta `PYTHON_EXE` del Jenkinsfile es específica del equipo y debe adaptarse si se migra el trabajo.

### Credenciales

| ID de Jenkins | Tipo | Uso |
|---|---|---|
| `github-dataops-token` | Credencial Git | Acceso al repositorio privado |
| `dataops-env` | Secret file | Variables de conexión a PostgreSQL |
| `azure-blob-sas` | Secret text | Lectura del CSV en el Storage de origen |
| `azure-datalake-sas` | Secret text | Publicación y validación del Parquet en Data Lake Gen2 |

Una credencial histórica `dataops-comisiones-csv` puede existir en Jenkins, pero **la ejecución #14 ya descargó el CSV desde Azure**, no desde ese archivo secreto.

Los tokens SAS deben tener permisos mínimos y vencimiento controlado. Nunca publicar sus valores ni capturas que los revelen.

## 9. Pipeline CI/CD implementado

| Etapa | Acción |
|---|---|
| Verificar entorno | Comprobar Python y Git |
| Preparar dependencias | Preparar `.venv` e instalar paquetes |
| CI - Ejecutar ETL | Descargar CSV desde Azure, consultar PostgreSQL y generar Parquet |
| CI - Pruebas automatizadas | Ejecutar ocho pruebas con Pytest |
| CD - Desplegar DEV | Publicar Parquet en `stdataopslake2026/dataops-dev` |
| CD - Desplegar QAS | Publicar Parquet en `stdataopslake2026/dataops-qas` |
| Validar despliegue QAS | Leer y comprobar el Parquet en Azure |
| CD - Desplegar PRD | Publicar Parquet en `stdataopslake2026/dataops-prd` |
| Validar despliegue PRD | Leer y comprobar el Parquet en Azure |
| Post Actions | Limpiar archivos temporales sensibles y registrar resultado |

La publicación de datos en `stdataopslake2026` se realiza con `subir_azure.py` y la validación con `validar_azure.py`. No se ha implementado una aprobación manual previa a PRD ni se ha ejecutado un despliegue de infraestructura mediante plantillas ARM; el CD corresponde a la publicación del **artefacto de datos Parquet** en los contenedores existentes.

## 10. Evidencia de ejecución exitosa

**Jenkins, ejecución #14 — 14/11/2026, 23:42 (hora local mostrada en Jenkins).**

- Commit: `0f86ebe` — `feat: integrar Azure Data Lake Gen2 en pipeline CI CD`.
- CSV descargado desde Azure: **34 registros**.
- ETL: **48 empleados**, **S/ 480,043.40** consolidados.
- Pytest: **8 passed**.
- DEV: Parquet publicado en `stdataopslake2026/dataops-dev`.
- QAS: Parquet publicado y validado; **48 empleados**, **S/ 480,043.40**.
- PRD: Parquet publicado y validado; **48 empleados**, **S/ 480,043.40**.
- Resultado final: **`Finished: SUCCESS`**.

Registro final del pipeline:

```text
CI/CD completado: ETL, Pytest y despliegues DEV, QAS y PRD validados.
Finished: SUCCESS
```

La validación en QAS y PRD demuestra lectura del artefacto y controles registrados por el script; no implica una auditoría independiente de todas las reglas de negocio.

## 11. Evidencias para entregar

Adjuntar al informe final:

1. Captura del repositorio GitHub con el README y los scripts.
2. Captura de Jenkins con la ejecución **#14** exitosa.
3. Registro de consola de la ejecución #14, incluyendo extracción, conciliación y `8 passed`.
4. Registros de publicación DEV, QAS y PRD y validaciones QAS/PRD.
5. Capturas del portal Azure mostrando los contenedores `dataops-dev`, `dataops-qas` y `dataops-prd` con el Parquet.
6. Breve informe con objetivo, arquitectura, pruebas, resultados, hallazgos y limitaciones.

No incluir contraseñas, cadenas de conexión ni tokens SAS en capturas o archivos entregables.

## 12. Alcance frente a la rúbrica

- **Pipeline ADF o Python:** implementado con Python; genera Parquet.
- **Repositorio Git:** código, pruebas, Jenkinsfile y README versionados en GitHub.
- **CI/CD:** Jenkins ejecuta pruebas y publica/valida el Parquet en tres entornos lógicos.
- **Informe y evidencias:** se documentan resultados; las capturas y el informe final deben adjuntarse a la entrega.
- **Plantillas ARM:** se incluyen archivos de infraestructura como código para aprovisionar una cuenta ADLS Gen2 y tres contenedores. No se han desplegado ni validado contra Azure; el pipeline Jenkins actual publica datos en recursos previamente creados.

## 13. Conclusión

El proyecto integró datos de PostgreSQL y un CSV alojado en Azure, generó un Parquet conciliado y automatizó su prueba y publicación con GitHub y Jenkins. La ejecución #14 finalizó exitosamente, con ocho pruebas aprobadas y publicaciones en DEV, QAS y PRD, además de validaciones en QAS y PRD. La arquitectura usa una cuenta Blob para entrada y otra cuenta ADLS Gen2 con tres contenedores lógicos para salida. Las plantillas ARM se incluyen como definición reproducible no ejecutada; no hay aprobaciones manuales de producción.



## 14. Actualización ADLS Gen2 e infraestructura ARM (14/11/2026)

**Arquitectura vigente:** `stdataopscomisiones2026/dataops-comisiones/ComisionEmpleados_V1_202610.csv` es el origen de comisiones; `rrhh.empleado` en PostgreSQL es la otra fuente. Jenkins ejecuta el ETL y ocho pruebas Pytest; después publica `empleados_comisiones_202610.parquet` en los contenedores `dataops-dev`, `dataops-qas` y `dataops-prd` de la cuenta **ADLS Gen2 `stdataopslake2026`**, con espacio de nombres jerárquico habilitado. QAS y PRD se validan mediante descarga y comprobaciones.

**Evidencia verificada:** build Jenkins **#14**, commit `0f86ebe`, `8 passed`, `Finished: SUCCESS`, QAS/PRD con 48 empleados y S/ 480,043.40. Archivo: `EVIDENCIAS/Jenkins_Console_Output_14.txt`; capturas e informe complementario en `EVIDENCIAS/`. La ejecución no acredita despliegue de infraestructura ARM ni aislamiento de tres cuentas independientes.

**ARM (infraestructura como código):** `infra/adls-gen2-template.json` y `infra/adls-gen2-parameters.example.json` definen una **cuenta ADLS Gen2 nueva** y tres contenedores privados. Son archivos de referencia preparados para versionar; **no fueron desplegados ni probados en Azure**. No ejecutar sobre la cuenta existente `stdataopslake2026` sin revisar la configuración real y validar el cambio.

Ejemplo de validación (requiere Azure CLI instalado y sesión autenticada):

```powershell
az deployment group validate --resource-group rg-dataops-comisiones --template-file infra/adls-gen2-template.json --parameters @infra/adls-gen2-parameters.example.json
```

Para desplegar en una cuenta **nueva**, sustituir el nombre de ejemplo por uno globalmente único, confirmar suscripción, región, cuota y costes; después ejecutar `az deployment group create` con los mismos argumentos. El despliegue de infraestructura es un paso **manual e independiente** del Jenkinsfile actual.

**Seguridad:** los SAS son temporales y deben renovarse al caducar. No versionar `.env`, tokens, cadenas de conexión ni secretos de Jenkins.


## AUTOR 
WILLIAM JESUS FLORIANO ROMERO