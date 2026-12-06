// ============================================================
// DevOps Task Manager — Jenkins CI/CD Pipeline
// Declarative Jenkinsfile
// ============================================================

pipeline {
    agent any

    environment {
        DOCKER_USER  = credentials('docker-username')
        REGISTRY     = 'docker.io'
        BACKEND_IMG  = "${DOCKER_USER}/devops-task-manager-backend"
        FRONTEND_IMG = "${DOCKER_USER}/devops-task-manager-frontend"
        IMAGE_TAG    = "${BUILD_NUMBER}"
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
                echo "✅ Code source récupéré — Build #${BUILD_NUMBER}"
            }
        }

        stage('Backend Tests') {
            steps {
                dir('backend') {
                    sh '''
                        python -m venv venv
                        . venv/bin/activate
                        pip install -r requirements.txt
                        pytest tests/ -v --tb=short
                    '''
                }
                echo "✅ Tests backend réussis"
            }
        }

        stage('Frontend Build') {
            steps {
                dir('frontend') {
                    sh '''
                        npm ci
                        npm run build -- --configuration=production
                    '''
                }
                echo "✅ Build Angular réussi"
            }
        }

        stage('Docker Build') {
            steps {
                sh "docker build -t ${BACKEND_IMG}:${IMAGE_TAG} ./backend"
                sh "docker build -t ${FRONTEND_IMG}:${IMAGE_TAG} ./frontend"
                echo "✅ Images Docker construites avec le tag ${IMAGE_TAG}"
            }
        }

        stage('Push to Registry') {
            when {
                expression { env.GIT_BRANCH == 'origin/main' || env.BRANCH_NAME == 'main' }
            }
            steps {
                withCredentials([usernamePassword(
                    credentialsId: 'dockerhub-creds',
                    usernameVariable: 'DOCKER_U',
                    passwordVariable: 'DOCKER_P'
                )]) {
                    sh 'echo "$DOCKER_P" | docker login -u "$DOCKER_U" --password-stdin'
                    sh "docker push ${BACKEND_IMG}:${IMAGE_TAG}"
                    sh "docker push ${FRONTEND_IMG}:${IMAGE_TAG}"
                    sh "docker tag ${BACKEND_IMG}:${IMAGE_TAG} ${BACKEND_IMG}:latest"
                    sh "docker tag ${FRONTEND_IMG}:${IMAGE_TAG} ${FRONTEND_IMG}:latest"
                    sh "docker push ${BACKEND_IMG}:latest"
                    sh "docker push ${FRONTEND_IMG}:latest"
                }
                echo "✅ Images publiées sur Docker Hub"
            }
        }
    }

    post {
        always {
            cleanWs()
        }
        success {
            echo "🎉 Pipeline terminé avec succès — Build #${BUILD_NUMBER}"
        }
        failure {
            echo "❌ Pipeline échoué — Build #${BUILD_NUMBER}"
        }
    }
}
