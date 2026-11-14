
pipeline {
    agent any

    options {
        timestamps()
        disableConcurrentBuilds()
    }

    stages {
        stage('Verificar entorno') {
            steps {
                bat 'python --version'
                bat 'git --version'
            }
        }

        stage('Verificar archivos') {
            steps {
                bat 'if not exist etl_comisiones.py exit /b 1'
                bat 'if not exist requirements.txt exit /b 1'
                bat 'if not exist tests\\test_etl.py exit /b 1'
                echo 'Archivos del proyecto encontrados.'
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
