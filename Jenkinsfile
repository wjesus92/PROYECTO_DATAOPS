
pipeline {
    agent any

    options {
        timestamps()
        disableConcurrentBuilds()
    }

    environment {
        PYTHON_EXE = 'C:\\Users\\William\\AppData\\Local\\Python\\pythoncore-3.15-64\\python.exe'
    }

    stages {
        stage('Verificar entorno') {
            steps {
                bat '"%PYTHON_EXE%" --version'
                bat 'git --version'
            }
        }

        stage('Preparar dependencias') {
            steps {
                bat 'if not exist .venv\\Scripts\\python.exe "%PYTHON_EXE%" -m venv .venv'
                bat '".venv\\Scripts\\python.exe" -m pip install -r requirements.txt'
            }
        }

        stage('CI - Ejecutar ETL') {
            steps {
                withCredentials([
                    file(credentialsId: 'dataops-env', variable: 'ENV_FILE'),
                    string(credentialsId: 'azure-blob-sas', variable: 'AZURE_BLOB_SAS')
                ]) {
                    bat '''
                    @echo off
                    copy /Y "%ENV_FILE%" ".env" >nul
                    if errorlevel 1 exit /b 1
                    ".venv\\Scripts\\python.exe" etl_comisiones.py
                    '''
                }
            }
        }

        stage('CI - Pruebas automatizadas') {
            steps {
                bat '".venv\\Scripts\\python.exe" -m pytest tests/ -v'
            }
        }

        stage('CD - Desplegar DEV') {
            steps {
                withEnv(['DATAOPS_ENTORNO=DEV']) {
                    withCredentials([
                        string(credentialsId: 'azure-datalake-sas', variable: 'AZURE_DATALAKE_SAS')
                    ]) {
                        bat '".venv\\Scripts\\python.exe" subir_azure.py'
                    }
                }
            }
        }

        stage('CD - Desplegar QAS') {
            steps {
                withEnv(['DATAOPS_ENTORNO=QAS']) {
                    withCredentials([
                        string(credentialsId: 'azure-datalake-sas', variable: 'AZURE_DATALAKE_SAS')
                    ]) {
                        bat '".venv\\Scripts\\python.exe" subir_azure.py'
                    }
                }
            }
        }

        stage('Validar despliegue QAS') {
            steps {
                withEnv(['DATAOPS_ENTORNO=QAS']) {
                    withCredentials([
                        string(credentialsId: 'azure-datalake-sas', variable: 'AZURE_DATALAKE_SAS')
                    ]) {
                        bat '".venv\\Scripts\\python.exe" validar_azure.py'
                    }
                }
            }
        }

        stage('CD - Desplegar PRD') {
            steps {
                withEnv(['DATAOPS_ENTORNO=PRD']) {
                    withCredentials([
                        string(credentialsId: 'azure-datalake-sas', variable: 'AZURE_DATALAKE_SAS')
                    ]) {
                        bat '".venv\\Scripts\\python.exe" subir_azure.py'
                    }
                }
            }
        }

        stage('Validar despliegue PRD') {
            steps {
                withEnv(['DATAOPS_ENTORNO=PRD']) {
                    withCredentials([
                        string(credentialsId: 'azure-datalake-sas', variable: 'AZURE_DATALAKE_SAS')
                    ]) {
                        bat '".venv\\Scripts\\python.exe" validar_azure.py'
                    }
                }
            }
        }
    }

    post {
        always {
            bat '''
            @echo off
            if exist ".env" del /Q ".env"
            if exist "ComisionEmpleados_V1_202610.csv" del /Q "ComisionEmpleados_V1_202610.csv"
            '''
        }

        success {
            echo 'CI/CD completado: ETL, Pytest y despliegues DEV, QAS y PRD validados.'
        }

        failure {
            echo 'Error en CI/CD. Revisar Console Output.'
        }
    }
}
