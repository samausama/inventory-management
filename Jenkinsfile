pipeline {
    agent any

    stages {
        stage('Checkout') {
            steps {
                echo 'Checking out Smart Inventory project'
                checkout scm
            }
        }

        stage('Verify') {
            steps {
                echo 'Verifying project files'
                sh 'ls -la'
                sh 'git log -1 --oneline'
            }
        }

        stage('Docker Build') {
            steps {
                echo 'Building Smart Inventory Docker Image'
                sh 'docker build -t smart-inventory:${BUILD_NUMBER} .'
            }
        }

        stage('Build Complete') {
            steps {
                echo 'Smart Inventory CI Pipeline completed successfully!'
            }
        }
    }
}
