pipeline {
    agent any

    environment {
        // Make sure these two IDs match the "ID" field in Manage Jenkins > Credentials
        WEBEX_BOT_TOKEN = credentials('YjAxOWUzZWQtNzdjOC00NzE3LTg2YTItNmY3NWExMjNhNWQxNzVjOTJjYWItZjAz_P0A1_aaf8346d-78c8-4729-aa48-8bce15a5c4dc')
        WEBEX_ROOM_ID   = credentials('Y2lzY29zcGFyazovL3VybjpURUFNOnVzLXdlc3QtMl9yL1JPT00vNzVhZTFjZDAtZWI5Ny0xMWYxLWJjZDUtMmZlOGZjZjE1YThi')
        IMAGE_NAME      = "secure-pipeline-app:latest"
        VULN_COUNT      = "0"
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Unit Tests') {
            steps {
                bat 'python -m pip install -r requirements.txt'
                bat 'python -m pytest test_app.py -v'
            }
        }

        stage('Build Docker Image') {
            steps {
                bat "docker build -t %IMAGE_NAME% ."
            }
        }

        stage('Trivy Security Scan') {
            steps {
                script {
                    def exitCode = bat(
                        script: """
                            docker run --rm -v /var/run/docker.sock:/var/run/docker.sock ^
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
                    bat 'terraform init'
                    bat 'terraform apply -auto-approve'
                }
            }
        }
    }

    post {
        success {
            script {
                node {
                    checkout scm
                    bat "python notify_webex.py success %VULN_COUNT%"
                }
            }
        }
        failure {
            script {
                node {
                    checkout scm
                    bat "python notify_webex.py failure %VULN_COUNT%"
                }
            }
        }
    }
}
