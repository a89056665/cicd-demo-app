pipeline {
    agent any

    parameters {
        string(name: 'REPO_URL',
               defaultValue: 'https://github.com/a89056665/cicd-demo-app.git',
               description: 'HTTPS-ссылка на репозиторий')
        string(name: 'GIT_BRANCH',
               defaultValue: 'master',
               description: 'Ветка для сборки')
        booleanParam(name: 'RUN_TESTS',
                     defaultValue: true,
                     description: 'Выполнять unit-тесты')
    }

    stages {
        stage('Checkout') {
            steps {
                deleteDir()
                git url: params.REPO_URL, branch: params.GIT_BRANCH
                script {
                    env.COMMIT_SHA = sh(script: 'git rev-parse HEAD', returnStdout: true).trim()
                }
                echo "Ветка: ${params.GIT_BRANCH}"
                echo "Полный SHA коммита: ${env.COMMIT_SHA}"
            }
        }

        stage('Validate') {
            steps {
                sh '''
                    for f in README.md requirements.txt; do
                        [ -f "$f" ] || { echo "ОШИБКА: нет файла $f"; exit 1; }
                    done
                    for d in src tests; do
                        [ -d "$d" ] || { echo "ОШИБКА: нет каталога $d"; exit 1; }
                    done
                    echo "Структура проекта в порядке"
                '''
            }
        }

        stage('Test') {
            when {
                expression { return params.RUN_TESTS }
            }
            steps {
                sh 'python3 -m unittest discover -s tests -v'
            }
        }

        stage('Build') {
            steps {
                sh '''
                    echo "Build number: ${BUILD_NUMBER}" > build-info.txt
                    echo "Commit SHA: ${COMMIT_SHA}" >> build-info.txt
                    tar -czf app.tar.gz src tests README.md requirements.txt build-info.txt
                '''
            }
        }

        stage('Archive') {
            steps {
                archiveArtifacts artifacts: 'app.tar.gz', fingerprint: true
            }
        }
    }

    post {
        success {
            echo 'Сборка завершена успешно'
        }
        failure {
            echo 'Сборка завершилась неуспешно'
        }
    }
}
