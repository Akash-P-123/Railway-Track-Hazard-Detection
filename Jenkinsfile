
pipeline {
    agent any

    options {
        timestamps()
        disableConcurrentBuilds()
        skipDefaultCheckout(true)
    }

    environment {
        DOCKERHUB_REPO = 'akashp19/railway-hazard-detection'
        IMAGE_TAG = "${BUILD_NUMBER}"
    }

    stages {

        // 1. Checkout source code
        stage('Checkout') {
            steps {
                echo 'Checking out Railway Track Hazard Detection...'
                checkout scm
            }
        }

        // 2. Install minimum test dependencies and run tests
        stage('Unit Tests') {
            steps {
                echo 'Installing test dependencies...'

                sh '''
                    python3 -m venv .ci-venv

                    .ci-venv/bin/python -m pip install --upgrade pip

                    .ci-venv/bin/python -m pip install \
                        -r application/requirements-ci.txt

                    echo "Running unit tests..."

                    PYTHONPATH=application \
                    .ci-venv/bin/python -m pytest \
                        -v application/tests/
                '''
            }
        }

        // 3. SonarQube Cloud analysis
        stage('SonarQube Analysis') {
            steps {
                script {
                    def scannerHome = tool 'SonarScanner'

                    withSonarQubeEnv('sonarqube') {
                        withEnv(["SCANNER_HOME=${scannerHome}"]) {
                            sh '''
                                "$SCANNER_HOME/bin/sonar-scanner" \
                                  -Dsonar.projectKey=Akash-P-123_Railway-Track-Hazard-Detection \
                                  -Dsonar.organization=akash-p-123 \
                                  -Dsonar.sources=application \
                                  -Dsonar.tests=application/tests \
                                  -Dsonar.test.inclusions=application/tests/**/*.py \
                                  -Dsonar.python.version=3.11 \
                                  -Dsonar.sourceEncoding=UTF-8
                            '''
                        }
                    }
                }
            }
        }

        // 4. Build Docker image and push to Docker Hub
        stage('Docker Build and Push') {
            steps {
                withCredentials([
                    usernamePassword(
                        credentialsId: 'dockerhub-credentials',
                        usernameVariable: 'DOCKER_USER',
                        passwordVariable: 'DOCKER_TOKEN'
                    )
                ]) {
                    sh '''
                        set +x

                        trap 'docker logout >/dev/null 2>&1 || true' EXIT

                        echo "$DOCKER_TOKEN" | docker login \
                            --username "$DOCKER_USER" \
                            --password-stdin

                        echo "Building Docker image..."

                        docker build \
                            -t "$DOCKERHUB_REPO:$IMAGE_TAG" \
                            -t "$DOCKERHUB_REPO:latest" \
                            -f application/Dockerfile \
                            application

                        echo "Pushing versioned image..."

                        docker push "$DOCKERHUB_REPO:$IMAGE_TAG"

                        echo "Pushing latest image..."

                        docker push "$DOCKERHUB_REPO:latest"

                        echo "Docker images pushed successfully."
                    '''
                }
            }
        }
    }

    post {
        success {
            echo 'Railway Track Hazard Detection CI completed successfully!'
            echo "Docker image: ${DOCKERHUB_REPO}:${IMAGE_TAG}"
            echo "Docker image: ${DOCKERHUB_REPO}:latest"
        }

        failure {
            echo 'CI pipeline failed. Check the Jenkins console output.'
        }

        always {
            sh 'rm -rf .ci-venv'
            echo 'Pipeline execution finished.'
        }
    }
}
