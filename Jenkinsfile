pipeline {
  agent any
  environment {
    DOCKERHUB_REPO = 'YOUR_DOCKERHUB_USERNAME/railway-hazard-detection'
    IMAGE_TAG = "${BUILD_NUMBER}"
  }
  stages {
    stage('Checkout') { steps { checkout scm } }
    stage('Unit tests') {
      steps {
        sh 'python3 -m pip install -r requirements.txt pytest'
        sh 'python3 -m pytest -q'
      }
    }
    stage('SonarQube') {
      steps {
        withSonarQubeEnv('sonarqube') {
          sh 'sonar-scanner -Dsonar.projectKey=railway-hazard-detection -Dsonar.sources=app.py,auth.py,database.py,detector.py -Dsonar.tests=tests'
        }
      }
    }
    stage('Quality Gate') {
      steps { timeout(time: 5, unit: 'MINUTES') { waitForQualityGate abortPipeline: true } }
    }
    stage('Docker build and push') {
      steps {
        withCredentials([usernamePassword(credentialsId: 'dockerhub-credentials', usernameVariable: 'DOCKER_USER', passwordVariable: 'DOCKER_TOKEN')]) {
          sh 'echo "$DOCKER_TOKEN" | docker login -u "$DOCKER_USER" --password-stdin'
          sh 'docker build -t "$DOCKERHUB_REPO:$IMAGE_TAG" .'
          sh 'docker push "$DOCKERHUB_REPO:$IMAGE_TAG"'
          sh 'docker logout'
        }
      }
    }
  }
}
