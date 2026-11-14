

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
                bat 'whoami'
            }
        }

        stage('Verificar archivos') {
            steps {
                bat 'if not exist etl_comisiones.py exit /b 1'
                bat 'if not exist requirements.txt exit /b 1'
                bat 'if not exist tests\\test_etl.py exit /b 1'
                echo 'Archivos del proyecto encontrados correctamente.'
            }
        }
    }

    post {
        success {
            echo 'Pipeline inicial ejecutado correctamente.'
        }

        failure {
            echo 'Error en el pipeline. Revisar Console Output.'
        }
    }
}
