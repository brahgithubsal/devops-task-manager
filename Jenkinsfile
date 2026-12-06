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

        // ---------------- Continuous Deployment ----------------
        // Runs only if every previous stage (tests, builds, push) succeeded.
        // The kubeconfig lives in the Jenkins home volume (never in the repo).
        stage('Deploy to Minikube') {
            when {
                expression { env.GIT_BRANCH == 'origin/main' || env.BRANCH_NAME == 'main' }
            }
            environment {
                KUBECONFIG = '/var/jenkins_home/.kube/minikube-config'
                K8S_NS     = 'devops-task-manager'
            }
            steps {
                // Single-quoted: the shell (not Groovy) expands the variables, so no secret is interpolated.
                sh '''
                    set -eu
                    # 1) Render the existing manifests with the image built by THIS run.
                    #    A unique tag (BUILD_NUMBER) forces Kubernetes to pull the new image.
                    rm -rf k8s-rendered && mkdir k8s-rendered
                    for f in k8s/*.yaml; do
                        sed -e "s|username/devops-task-manager-backend:latest|${BACKEND_IMG}:${IMAGE_TAG}|" \
                            -e "s|username/devops-task-manager-frontend:latest|${FRONTEND_IMG}:${IMAGE_TAG}|" \
                            "$f" > "k8s-rendered/$(basename "$f")"
                    done

                    # 2) Apply: namespace first, DB init script (single source: database/init.sql), then everything.
                    kubectl apply -f k8s-rendered/namespace.yaml
                    kubectl -n "$K8S_NS" create configmap postgres-init \
                        --from-file=init.sql=database/init.sql --dry-run=client -o yaml | kubectl apply -f -
                    kubectl apply -f k8s-rendered/

                    # 3) Wait for the rollouts; dump diagnostics if one fails.
                    diag() { kubectl -n "$K8S_NS" get pods -o wide; kubectl -n "$K8S_NS" describe pods | tail -40; exit 1; }
                    kubectl -n "$K8S_NS" rollout status statefulset/postgres --timeout=240s || diag
                    kubectl -n "$K8S_NS" rollout status deployment/backend   --timeout=240s || diag
                    kubectl -n "$K8S_NS" rollout status deployment/frontend  --timeout=240s || diag

                    # 4) Verify: running images, pod health, and a real request through the stack.
                    kubectl -n "$K8S_NS" get deploy,statefulset,pods,svc -o wide
                    for d in backend frontend; do
                        echo "$d image: $(kubectl -n "$K8S_NS" get deploy "$d" -o jsonpath='{.spec.template.spec.containers[0].image}')"
                    done
                    kubectl -n "$K8S_NS" wait --for=condition=Ready pod -l app=backend  --timeout=120s
                    kubectl -n "$K8S_NS" wait --for=condition=Ready pod -l app=frontend --timeout=120s
                    # (retry: an old pod may still be terminating right after the rollout)
                    ok=0
                    for i in 1 2 3 4 5; do
                        if kubectl -n "$K8S_NS" exec deploy/backend -- python -c "import urllib.request as u; print(u.urlopen('http://localhost:5000/api/health').read().decode())" \
                           && kubectl -n "$K8S_NS" exec deploy/frontend -- wget -qO- http://127.0.0.1/api/tasks > /tmp/tasks.json; then ok=1; break; fi
                        sleep 5
                    done
                    [ "$ok" = 1 ] || { echo "Smoke test failed"; diag; }
                    head -c 300 /tmp/tasks.json; echo
                '''
                echo "✅ Déploiement Kubernetes (Minikube) réussi — image tag ${IMAGE_TAG}"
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
