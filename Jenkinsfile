pipeline {
    agent any

    parameters {
        string(name: 'REPO_URL',
               defaultValue: 'https://github.com/a89056665/cicd-demo-app.git',
               description: 'URL собственного Fork')
        string(name: 'GIT_BRANCH',
               defaultValue: 'master',
               description: 'Ветка для Checkout')
        booleanParam(name: 'RUN_TESTS',
                     defaultValue: true,
                     description: 'Запускать ли тесты')
        booleanParam(name: 'DEPLOY',
                     defaultValue: false,
                     description: 'Разрешать ли локальный деплой')
        string(name: 'APP_PORT',
               defaultValue: '18080',
               description: 'Порт хоста для приложения')
    }

    stages {
        stage('Checkout') {
            steps {
                deleteDir()
                script {
                    try {
                        git url: params.REPO_URL, branch: params.GIT_BRANCH
                    } catch (err) {
                        error("Checkout не удался: проверьте REPO_URL и ветку '${params.GIT_BRANCH}'. Причина: ${err.getMessage()}")
                    }
                    env.FULL_SHA = sh(script: 'git rev-parse HEAD', returnStdout: true).trim()
                    env.SHORT_SHA = sh(script: 'git rev-parse --short=7 HEAD', returnStdout: true).trim()
                    env.BRANCH_FOR_INFO = params.GIT_BRANCH
                }
                echo "Ветка: ${params.GIT_BRANCH}"
                echo "SHA коммита: ${env.FULL_SHA}"
                echo "BUILD_NUMBER: ${env.BUILD_NUMBER}"
            }
        }

        stage('Validate') {
            steps {
                script {
                    if (!params.REPO_URL?.trim()) {
                        error('ОШИБКА: REPO_URL не должен быть пустым')
                    }
                    if (!params.GIT_BRANCH?.trim()) {
                        error('ОШИБКА: GIT_BRANCH не должен быть пустым')
                    }
                }
                sh '''
                    for f in README.md requirements.txt Dockerfile .dockerignore Jenkinsfile ansible/deploy.yml; do
                        [ -f "$f" ] || { echo "ОШИБКА: нет файла $f"; exit 1; }
                    done
                    for d in src tests ansible; do
                        [ -d "$d" ] || { echo "ОШИБКА: нет каталога $d"; exit 1; }
                    done

                    case "$APP_PORT" in
                        ''|*[!0-9]*) echo "ОШИБКА: APP_PORT должен быть целым числом, сейчас: '$APP_PORT'"; exit 1;;
                    esac
                    if [ "$APP_PORT" -lt 1024 ] || [ "$APP_PORT" -gt 65535 ]; then
                        echo "ОШИБКА: APP_PORT должен быть в диапазоне 1024-65535, сейчас: $APP_PORT"
                        exit 1
                    fi

                    if [ "$DEPLOY" = "true" ] && [ "$RUN_TESTS" != "true" ]; then
                        echo "ОШИБКА: DEPLOY=true запрещён при RUN_TESTS=false (деплой без тестов)"
                        exit 1
                    fi
                    echo "Проверка параметров и структуры проекта пройдена"
                '''
            }
        }

        stage('Lint') {
            steps {
                sh '''
                    python3 -m venv .venv
                    . .venv/bin/activate
                    pip install --quiet -r requirements.txt flake8 coverage
                    flake8 src tests
                '''
            }
        }

        stage('Test') {
            when {
                expression { return params.RUN_TESTS }
            }
            steps {
                sh '''
                    . .venv/bin/activate
                    coverage run -m unittest discover -s tests -v
                    coverage xml -o coverage.xml
                    coverage report
                '''
            }
        }

        stage('Build Image') {
            steps {
                script {
                    env.IMAGE_TAG = "student-app:${env.BUILD_NUMBER}-${env.SHORT_SHA}"
                }
                sh 'docker build -t "$IMAGE_TAG" .'
                sh '''
                    {
                        echo "Commit SHA: $FULL_SHA"
                        echo "Branch: $BRANCH_FOR_INFO"
                        echo "Build number: $BUILD_NUMBER"
                        echo "Image: $IMAGE_TAG"
                    } > build-info.txt
                    cat build-info.txt
                '''
            }
        }

        stage('Deploy') {
            when {
                expression { return params.DEPLOY }
            }
            steps {
                sh 'ansible-playbook ansible/deploy.yml -e "image_name=$IMAGE_TAG" -e "app_port=$APP_PORT"'
            }
        }

        stage('Verify') {
            when {
                expression { return params.DEPLOY }
            }
            steps {
                sh 'curl --fail --silent --show-error "http://127.0.0.1:$APP_PORT/health"'
            }
        }
    }

    post {
        always {
            echo "Итоговый статус: ${currentBuild.currentResult}"
            archiveArtifacts artifacts: 'build-info.txt, coverage.xml', allowEmptyArchive: true
        }
        success {
            echo 'Сборка завершена УСПЕШНО'
        }
        failure {
            echo 'Сборка завершилась НЕУСПЕШНО'
        }
    }
}
