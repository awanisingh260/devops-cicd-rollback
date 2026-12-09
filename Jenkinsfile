pipeline {
    agent any

    triggers { pollSCM('* * * * *') }   // check GitHub every minute

    options {
        disableConcurrentBuilds()
    }

    parameters {
        booleanParam(name: 'SIMULATE_FAILURE', defaultValue: false,
                     description: 'Deploy a broken release to demonstrate automatic rollback')
    }

    environment {
        IMAGE = "tasktracker:${env.BUILD_NUMBER}"
    }

    stages {
        stage('Checkout') {
            steps { checkout scm }
        }
        stage('Build Image') {
            steps { sh 'docker build --build-arg APP_VERSION=$BUILD_NUMBER -t $IMAGE .' }
        }
        stage('Unit Tests') {
            steps { sh 'docker run --rm $IMAGE python -m pytest -v -p no:cacheprovider' }
        }
        stage('Deploy with Health Check') {
            steps { sh 'bash scripts/deploy.sh $IMAGE ${SIMULATE_FAILURE:-false}' }
        }
    }

    post {
        success { echo "Version ${env.BUILD_NUMBER} deployed successfully" }
        failure { echo 'Pipeline failed - read the log of the failed stage' }
    }
}
