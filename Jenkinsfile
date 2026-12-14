pipeline {
    agent any

    environment {
        APP_DIR     = '/opt/infrapulse'
        EC2_USER    = 'ubuntu'
        EC2_HOST    = credentials('infrapulse-ec2-host')
        SSH_CRED_ID = 'infrapulse-ec2-ssh-key'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Install & Test') {
            steps {
                sh '''
                    python3 -m venv .venv
                    . .venv/bin/activate
                    pip install --upgrade pip
                    pip install -r app/requirements.txt
                    pytest -v app/tests/
                '''
            }
        }

        stage('Deploy to Ubuntu EC2') {
            steps {
                sshagent(credentials: [env.SSH_CRED_ID]) {
                    sh '''
                        rsync -avz --delete --exclude '.venv' --exclude '.git' \
                            ./ ${EC2_USER}@${EC2_HOST}:${APP_DIR}/

                        ssh -o StrictHostKeyChecking=no ${EC2_USER}@${EC2_HOST} "
                            cd ${APP_DIR} &&
                            python3 -m venv .venv &&
                            . .venv/bin/activate &&
                            pip install -r app/requirements.txt &&
                            sudo cp nginx/infrapulse.conf /etc/nginx/sites-available/infrapulse &&
                            sudo ln -sf /etc/nginx/sites-available/infrapulse /etc/nginx/sites-enabled/infrapulse &&
                            sudo rm -f /etc/nginx/sites-enabled/default &&
                            sudo nginx -t &&
                            sudo systemctl reload nginx &&
                            sudo cp systemd/infrapulse.service /etc/systemd/system/infrapulse.service &&
                            sudo systemctl daemon-reload &&
                            sudo systemctl enable infrapulse &&
                            sudo systemctl restart infrapulse
                        "
                    '''
                }
            }
        }

        stage('Health Check') {
            steps {
                sh '''
                    sleep 3
                    curl -fsS http://${EC2_HOST}/health
                '''
            }
        }
    }

    post {
        success {
            echo "Deployment succeeded for build #${env.BUILD_NUMBER}"
        }
        failure {
            echo "Pipeline failed at build #${env.BUILD_NUMBER}. Check console logs."
        }
    }
}
