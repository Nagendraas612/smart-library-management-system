pipeline {
    agent any

    environment {
        IMAGE_NAME = 'smart-library-management-system'
        CONTAINER_NAME = 'smart-library-ci'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Install Dependencies') {
            steps {
                bat '''
                    python -m venv .venv
                    .venv\\Scripts\\python.exe -m pip install --upgrade pip
                    .venv\\Scripts\\python.exe -m pip install -r requirements.txt coverage
                '''
            }
        }

        stage('Run Tests and Coverage') {
            steps {
                bat '''
                    .venv\\Scripts\\python.exe -m coverage run -m unittest discover -s tests -v
                    .venv\\Scripts\\python.exe -m coverage xml -o coverage.xml
                    .venv\\Scripts\\python.exe -m coverage report
                '''
            }
        }

        stage('SonarQube Analysis') {
            steps {
                script {
                    def scannerHome = tool 'SonarScanner'
                    withSonarQubeEnv('SonarQube') {
                        bat "\"${scannerHome}\\bin\\sonar-scanner.bat\""
                    }
                }
            }
        }

        stage('Quality Gate') {
            steps {
                timeout(time: 5, unit: 'MINUTES') {
                    waitForQualityGate abortPipeline: true
                }
            }
        }

        stage('Docker Build') {
            steps {
                bat 'docker build -t %IMAGE_NAME%:%BUILD_NUMBER% -t %IMAGE_NAME%:latest .'
            }
        }

        stage('Docker Smoke Test') {
            steps {
                bat '''
                    docker rm -f %CONTAINER_NAME% 2>nul || exit /b 0
                '''
                bat 'docker run -d --name %CONTAINER_NAME% -p 5001:5000 %IMAGE_NAME%:%BUILD_NUMBER%'
                bat '''
                    powershell -NoProfile -ExecutionPolicy Bypass -Command "$ok=$false; for($i=0; $i -lt 20; $i++){ try { $r=Invoke-WebRequest -UseBasicParsing http://localhost:5001/health -TimeoutSec 2; if($r.StatusCode -eq 200){ Write-Host $r.Content; $ok=$true; break } } catch { Start-Sleep -Seconds 2 } }; if(-not $ok){ docker logs %CONTAINER_NAME%; exit 1 }"
                '''
            }
        }
    }

    post {
        always {
            bat 'docker rm -f %CONTAINER_NAME% 2>nul || exit /b 0'
        }
        success {
            echo 'Pipeline completed successfully: tests, SonarQube Quality Gate, Docker build, and smoke test passed.'
        }
        failure {
            echo 'Pipeline failed. Check the failed stage console output.'
        }
    }
}
