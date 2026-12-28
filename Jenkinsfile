
pipeline {
    agent any

    environment {
        DOCKERHUB_REPO = 'akashp19/railway-hazard-detection'
        IMAGE_TAG = "${BUILD_NUMBER}"
    }

    stages {

        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Unit Tests') {
            steps {
                sh '''
                    python3 -m venv .ci-venv

                    .ci-venv/bin/python -m pip install \
                        -r application/requirements-ci.txt

                    PYTHONPATH=application \
                    .ci-venv/bin/python -m pytest -v application/tests/
                '''
            }
        }

        stage('SonarQube Analysis') {
            steps {
                withSonarQubeEnv('sonarqube') {
                    sh '''
                        sonar-scanner \
                            -Dsonar.projectKey=railway-hazard-detection \
                            -Dsonar.sources=application \
                            -Dsonar.tests=application/tests \
                            -Dsonar.python.version=3.11
                    '''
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
                        echo "$DOCKER_TOKEN" | docker login \
                            -u "$DOCKER_USER" \
                            --password-stdin

                        docker build \
                            -t "$DOCKERHUB_REPO:$IMAGE_TAG" \
                            -t "$DOCKERHUB_REPO:latest" \
                            -f application/Dockerfile \
                            application

                        docker push "$DOCKERHUB_REPO:$IMAGE_TAG"

                        docker push "$DOCKERHUB_REPO:latest"

                        docker logout
                    '''
                }
            }
        }
    }

    post {
        success {
            echo 'CI Pipeline completed successfully!'
            echo "Docker image: ${DOCKERHUB_REPO}:${IMAGE_TAG}"
        }

        failure {
            echo 'CI Pipeline failed. Check the failed stage in Jenkins.'
        }

        always {
            sh 'rm -rf .ci-venv'
        }
    }
}
