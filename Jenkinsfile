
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

        stage('Ejecutar ETL') {
            steps {
                withCredentials([
                    file(credentialsId: 'dataops-env', variable: 'ENV_FILE'),
                    file(credentialsId: 'dataops-comisiones-csv', variable: 'CSV_FILE')
                ]) {
                    bat '''
                    @echo off
                    copy /Y "%ENV_FILE%" ".env" >nul
                    if errorlevel 1 exit /b 1
                    copy /Y "%CSV_FILE%" "ComisionEmpleados_V1_202610.csv" >nul
                    if errorlevel 1 exit /b 1
                    ".venv\\Scripts\\python.exe" etl_comisiones.py
                    '''
                }
            }
        }

        stage('Pruebas automatizadas') {
            steps {
                bat '".venv\\Scripts\\python.exe" -m pytest tests/ -v'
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
            echo 'ETL y pruebas automatizadas ejecutadas correctamente.'
        }

        failure {
            echo 'Error en ETL o Pytest. Revisar Console Output.'
        }
    }
}
