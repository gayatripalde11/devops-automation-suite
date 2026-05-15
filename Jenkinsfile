pipeline {
    agent any

    environment {
        DOCKERHUB_CREDENTIALS = credentials('dockerhub-credentials')
        DOCKER_IMAGE          = "gayatripalde11/devops-automation-suite"
        DOCKER_TAG            = "${BUILD_NUMBER}"
        APP_DIR               = "app"
    }

    options {
        timestamps()
        timeout(time: 30, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '10'))
    }

    stages {

        // ── Stage 1: Checkout ───────────────────────────────────────────────
        stage('Checkout') {
            steps {
                echo "Checking out source code..."
                checkout scm
                sh 'echo "Branch: ${GIT_BRANCH}" && echo "Commit: ${GIT_COMMIT}"'
            }
        }

        // ── Stage 2: Lint ───────────────────────────────────────────────────
        stage('Lint') {
            steps {
                echo "Running Python linting..."
                dir("${APP_DIR}") {
                    sh '''
                        pip install flake8 --quiet
                        flake8 app.py --max-line-length=120 --ignore=E501 \
                            --format="%(path)s:%(row)d:%(col)d: %(code)s %(text)s"
                        echo "Lint passed!"
                    '''
                }
            }
        }

        // ── Stage 3: Test ───────────────────────────────────────────────────
        stage('Test') {
            steps {
                echo "Running unit tests..."
                dir("${APP_DIR}") {
                    sh '''
                        pip install -r requirements.txt --quiet
                        pytest test_app.py -v \
                            --tb=short \
                            --junit-xml=test-results.xml
                    '''
                }
            }
            post {
                always {
                    junit "${APP_DIR}/test-results.xml"
                }
            }
        }

        // ── Stage 4: Docker Build ────────────────────────────────────────────
        stage('Docker Build') {
            steps {
                echo "Building Docker image: ${DOCKER_IMAGE}:${DOCKER_TAG}"
                dir("${APP_DIR}") {
                    sh """
                        docker build \
                            --tag ${DOCKER_IMAGE}:${DOCKER_TAG} \
                            --tag ${DOCKER_IMAGE}:latest \
                            --label "build.number=${BUILD_NUMBER}" \
                            --label "git.commit=${GIT_COMMIT}" \
                            .
                        echo "Docker image built successfully"
                        docker images ${DOCKER_IMAGE}
                    """
                }
            }
        }

        // ── Stage 5: Docker Push ─────────────────────────────────────────────
        stage('Docker Push') {
            steps {
                echo "Pushing image to DockerHub..."
                sh """
                    echo \$DOCKERHUB_CREDENTIALS_PSW | \
                        docker login -u \$DOCKERHUB_CREDENTIALS_USR --password-stdin
                    docker push ${DOCKER_IMAGE}:${DOCKER_TAG}
                    docker push ${DOCKER_IMAGE}:latest
                    echo "Image pushed: ${DOCKER_IMAGE}:${DOCKER_TAG}"
                """
            }
        }

        // ── Stage 6: Deploy via Ansible ──────────────────────────────────────
        stage('Deploy') {
            steps {
                echo "Deploying to AWS EC2 via Ansible..."
                dir("ansible") {
                    sh """
                        ansible-playbook deploy.yml \
                            -i inventory.ini \
                            --extra-vars "docker_image=${DOCKER_IMAGE}:${DOCKER_TAG}" \
                            -v
                    """
                }
            }
        }

        // ── Stage 7: Smoke Test ──────────────────────────────────────────────
        stage('Smoke Test') {
            steps {
                echo "Running post-deploy smoke test..."
                sh '''
                    sleep 10
                    EC2_IP=$(cat ansible/inventory.ini | grep -v '\\[' | head -1 | tr -d ' ')
                    STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://$EC2_IP:5000/health)
                    if [ "$STATUS" = "200" ]; then
                        echo "Smoke test PASSED — app is live at http://$EC2_IP:5000"
                    else
                        echo "Smoke test FAILED — HTTP status: $STATUS"
                        exit 1
                    fi
                '''
            }
        }

    }

    post {
        success {
            echo """
            ✅ Pipeline SUCCESS
            Image : ${DOCKER_IMAGE}:${DOCKER_TAG}
            Build : ${BUILD_NUMBER}
            """
        }
        failure {
            echo "❌ Pipeline FAILED at stage. Check logs above."
        }
        always {
            sh "docker logout || true"
            cleanWs()
        }
    }
}
