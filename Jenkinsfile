pipeline {
    agent any

    environment {
        WEBEX_BOT_TOKEN = credentials('webex-bot-token')
        WEBEX_ROOM_ID   = credentials('webex-room-id')
        IMAGE_NAME      = "secure-pipeline-app:latest"
        VULN_COUNT      = "0"
        PYTHON_EXE      = 'C:\\Users\\fadia\\AppData\\Local\\Programs\\Python\\Python314\\python.exe'
        DOCKER_EXE      = 'C:\\Users\\fadia\\AppData\\Local\\Programs\\DockerDesktop\\resources\\bin\\docker.exe'
        TERRAFORM_EXE   = 'C:\\Users\\fadia\\OneDrive\\Desktop\\secure-pipeline\\terraform\\terraform.exe'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Unit Tests') {
            steps {
                bat '"%PYTHON_EXE%" -m pip install -r requirements.txt'
                bat '"%PYTHON_EXE%" -m pytest test_app.py -v'
            }
        }

        stage('Build Docker Image') {
            steps {
                bat '"%DOCKER_EXE%" build -t %IMAGE_NAME% .'
            }
        }

        stage('Trivy Security Scan') {
            steps {
                script {
                    def exitCode = bat(
                        script: """
                            "%DOCKER_EXE%" run --rm -v //var/run/docker.sock:/var/run/docker.sock ^
                            aquasec/trivy image --exit-code 1 --severity HIGH,CRITICAL ^
                            --format json --output trivy-report.json %IMAGE_NAME% || exit 0
                        """,
                        returnStatus: true
                    )

                    def vulnCount = 0
                    if (fileExists('trivy-report.json')) {
                        def report = readJSON file: 'trivy-report.json'
                        report.Results.each { result ->
                            if (result.Vulnerabilities) {
                                vulnCount += result.Vulnerabilities.size()
                            }
                        }
                    }
                    env.VULN_COUNT = vulnCount.toString()

                    if (exitCode != 0) {
                        error("Trivy found HIGH or CRITICAL vulnerabilities. Stopping pipeline.")
                    }
                }
            }
        }

        stage('Terraform Deploy') {
            steps {
                dir('terraform') {
                    bat '"%DOCKER_EXE%" rm -f secure-pipeline-app || exit 0'
                    bat '"%TERRAFORM_EXE%" init'
                    bat '"%TERRAFORM_EXE%" apply -auto-approve -state="C:\\ProgramData\\Jenkins\\secure-pipeline.tfstate"'
                }
            }
        }
    }

    post {
        success {
            withCredentials([
                string(credentialsId: 'webex-bot-token', variable: 'WEBEX_BOT_TOKEN'),
                string(credentialsId: 'webex-room-id', variable: 'WEBEX_ROOM_ID')
            ]) {
                bat '"%PYTHON_EXE%" notify_webex.py success %VULN_COUNT%'
            }
        }
        failure {
            withCredentials([
                string(credentialsId: 'webex-bot-token', variable: 'WEBEX_BOT_TOKEN'),
                string(credentialsId: 'webex-room-id', variable: 'WEBEX_ROOM_ID')
            ]) {
                bat '"%PYTHON_EXE%" notify_webex.py failure %VULN_COUNT%'
            }
        }
    }
}
