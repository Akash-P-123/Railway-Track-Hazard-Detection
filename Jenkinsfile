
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

        // 3. SonarCloud analysis
        stage('SonarCloud Analysis') {
            steps {
                script {
                    def scannerHome = tool 'SonarScanner'

                    withSonarQubeEnv('SonarCloud') {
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

        // 4. Automatically create Docker Hub repository if missing,
        //    then build and push Docker images.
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

                        REPO_NAME="${DOCKERHUB_REPO#*/}"

                        echo "Authenticating with Docker Hub API..."

                        LOGIN_RESPONSE=$(python3 -c '
import json, os
print(json.dumps({
    "username": os.environ["DOCKER_USER"],
    "password": os.environ["DOCKER_TOKEN"]
}))
')

                        API_TOKEN=$(curl -fsS \
                            -X POST \
                            https://hub.docker.com/v2/users/login/ \
                            -H "Content-Type: application/json" \
                            -d "$LOGIN_RESPONSE" | \
                            python3 -c '
import json, sys
print(json.load(sys.stdin)["token"])
')

                        echo "Checking Docker Hub repository..."

                        STATUS=$(curl -sS -o /dev/null -w "%{http_code}" \
                            -H "Authorization: JWT $API_TOKEN" \
                            "https://hub.docker.com/v2/repositories/$DOCKER_USER/$REPO_NAME/")

                        if [ "$STATUS" = "404" ]; then

                            echo "Repository does not exist. Creating..."

                            CREATE_STATUS=$(curl -sS \
                                -o /tmp/dockerhub-create.json \
                                -w "%{http_code}" \
                                -X POST \
                                "https://hub.docker.com/v2/repositories/$DOCKER_USER/$REPO_NAME/" \
                                -H "Authorization: JWT $API_TOKEN" \
                                -H "Content-Type: application/json" \
                                -d "{
                                    \\"name\\": \\"$REPO_NAME\\",
                                    \\"namespace\\": \\"$DOCKER_USER\\",
                                    \\"is_private\\": false
                                }")

                            if [ "$CREATE_STATUS" != "201" ]; then
                                echo "Repository creation failed: HTTP $CREATE_STATUS"
                                cat /tmp/dockerhub-create.json
                                rm -f /tmp/dockerhub-create.json
                                exit 1
                            fi

                            echo "Docker Hub repository created successfully."

                            rm -f /tmp/dockerhub-create.json

                        elif [ "$STATUS" = "200" ]; then

                            echo "Docker Hub repository already exists."

                        else

                            echo "Unable to check repository. HTTP $STATUS"
                            exit 1

                        fi

                        echo "Logging into Docker Hub..."

                        echo "$DOCKER_TOKEN" | docker login \
                            --username "$DOCKER_USER" \
                            --password-stdin

                        trap 'docker logout >/dev/null 2>&1 || true' EXIT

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
