
pipeline {
    agent any

    options {
        timestamps()
        disableConcurrentBuilds()
        skipDefaultCheckout(true)
    }

    environment {
        DOCKERHUB_REPO = 'akash19p/railway-hazard-detection'
        IMAGE_TAG = "${BUILD_NUMBER}"
    }

    stages {

        stage('Checkout') {
            steps {
                echo 'Checking out Railway Track Hazard Detection...'
                checkout scm
            }
        }

        stage('Unit Tests') {
            steps {
                echo 'Installing CI test dependencies...'

                sh '''
                    set -eu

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

        stage('SonarCloud Analysis') {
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

        stage('Docker Repository Check') {
            steps {
                sh '''
                    set -eu

                    NAMESPACE="${DOCKERHUB_REPO%%/*}"
                    REPOSITORY="${DOCKERHUB_REPO#*/}"

                    RESPONSE_FILE=$(mktemp)
                    trap 'rm -f "$RESPONSE_FILE"' EXIT

                    echo "Checking Docker Hub repository..."
                    echo "$DOCKERHUB_REPO"

                    STATUS=$(curl -sS \
                        -o "$RESPONSE_FILE" \
                        -w "%{http_code}" \
                        "https://hub.docker.com/v2/namespaces/$NAMESPACE/repositories/$REPOSITORY")

                    if [ "$STATUS" = "200" ]; then
                        echo "Docker Hub repository exists."
                    elif [ "$STATUS" = "404" ]; then
                        echo "ERROR: Docker Hub repository does not exist."
                        echo "Create a public repository manually:"
                        echo "https://hub.docker.com/repository/create"
                        exit 1
                    else
                        echo "ERROR: Docker Hub repository check returned HTTP $STATUS"
                        cat "$RESPONSE_FILE"
                        exit 1
                    fi
                '''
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
                        set +x
                        set -eu

                        trap 'docker logout >/dev/null 2>&1 || true' EXIT

                        echo "Validating Docker Hub credentials..."

                        if [ "$DOCKER_USER" != "akash19p" ]; then
                            echo "ERROR: Jenkins Docker Hub username must be akash19p."
                            exit 1
                        fi

                        echo "Logging into Docker Hub..."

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
