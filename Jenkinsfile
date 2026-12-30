// Pipeline pour un agent Jenkins sous Windows.
// Web Tours doit etre demarre (StartServer.bat) sur la meme machine.
pipeline {
    agent any
    environment {
        WEBTOURS_URL = 'http://127.0.0.1:1080'
        HEADLESS = '1'
    }
    stages {
        stage('Installation') {
            steps {
                bat 'python -m venv .venv'
                bat '.venv\\Scripts\\python -m pip install -r requirements.txt'
            }
        }
        stage('Verifier Web Tours') {
            steps {
                bat 'curl --fail --silent --output NUL %WEBTOURS_URL%/WebTours/index.htm'
            }
        }
        stage('Tests Selenium') {
            steps {
                // Un test en echec rend le build instable, sans arreter le pipeline.
                bat returnStatus: true, script: '.venv\\Scripts\\python -m pytest --junitxml=reports\\junit.xml --html=reports\\rapport.html --self-contained-html'
            }
        }
    }
    post {
        always {
            junit 'reports/junit.xml'
            archiveArtifacts artifacts: 'reports/**', allowEmptyArchive: true
        }
    }
}
