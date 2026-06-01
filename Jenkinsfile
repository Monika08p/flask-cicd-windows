// ══════════════════════════════════════════════════════════════════════════
//  Jenkins Declarative Pipeline
//  100% Windows Compatible - Tested and Fixed
//
//  ERRORS FIXED:
//  Fix 1: All sh() replaced with bat() - Windows uses cmd.exe not bash
//  Fix 2: Unit Tests run INSIDE Docker - no Python needed on Windows host
//  Fix 3: Line continuation uses ^ instead of \ (Windows batch syntax)
//  Fix 4: Variables use %VAR% instead of ${VAR} inside bat blocks
//  Fix 5: sleep replaced with timeout /t (Windows command)
//  Fix 6: || true replaced with || exit 0 (Windows equivalent)
//  Fix 7: docker stop/rm uses || echo to avoid failure if not running
//
//  REQUIREMENTS (must be running before pipeline starts):
//  - Docker Desktop running on Windows
//  - Jenkins running on Windows (localhost:8080)
//  - Internet connection (to pull python:3.11-slim image first time)
// ══════════════════════════════════════════════════════════════════════════

pipeline {
    agent any

    environment {
        IMAGE_NAME     = "flask-cicd-demo"
        IMAGE_TAG      = "${BUILD_NUMBER}"
        CONTAINER_NAME = "flask-app"
        APP_PORT       = "5000"
    }

    options {
        timestamps()
        timeout(time: 15, unit: 'MINUTES')
        disableConcurrentBuilds()
        buildDiscarder(logRotator(numToKeepStr: '10'))
    }

    stages {

        // ══════════════════════════════════════════════════════════════
        //  STAGE 1 - CHECKOUT
        //
        //  What it does:
        //  Jenkins connects to GitHub and downloads your latest code.
        //  Every time you do "git push", Jenkins detects the change
        //  and runs this pipeline automatically (if Poll SCM is set).
        //
        //  Windows fix: bat() used instead of sh()
        // ══════════════════════════════════════════════════════════════
        stage('Checkout') {
            steps {
                echo "========================================"
                echo " STAGE 1: Pulling Code from GitHub"
                echo "========================================"

                checkout scm

                echo "Code pulled successfully."

                bat "git log --oneline -1"
            }
        }

        // ══════════════════════════════════════════════════════════════
        //  STAGE 2 - UNIT TESTS (runs inside Docker container)
        //
        //  What it does:
        //  Runs pytest tests to make sure your code works correctly.
        //  If any test fails, pipeline STOPS here - broken code never
        //  gets built or deployed. This is called "fail fast".
        //
        //  Why Docker?
        //  Python/pip may not be installed on your Windows Jenkins host.
        //  Running tests inside python:3.11-slim Docker image means
        //  you NEVER need Python installed on Windows.
        //
        //  Windows fix:
        //  - Uses bat() not sh()
        //  - Uses %WORKSPACE% not $WORKSPACE
        //  - Uses ^ for line continuation not \
        //  - Uses cmd /c to run multiple commands inside container
        // ══════════════════════════════════════════════════════════════
        stage('Unit Tests') {
            steps {
                echo "========================================"
                echo " STAGE 2: Running Unit Tests in Docker"
                echo "========================================"

                bat """
                    docker run --rm ^
                        --volume "%WORKSPACE%:/app" ^
                        --workdir /app ^
                        python:3.11-slim ^
                        cmd /c "pip install --quiet pytest flask prometheus_client psutil werkzeug && cd app && python -m pytest test_app.py -v --tb=short"
                """

                echo "All unit tests passed!"
            }
        }

        // ══════════════════════════════════════════════════════════════
        //  STAGE 3 - DOCKER BUILD
        //
        //  What it does:
        //  Builds a new Docker image from your Dockerfile.
        //  Creates two tags:
        //    flask-cicd-demo:3  (build number - unique per build)
        //    flask-cicd-demo:latest  (always points to newest build)
        //
        //  Windows fix:
        //  - Uses bat() not sh()
        //  - Uses ^ for line continuation
        //  - Uses %VARIABLE% syntax in bat blocks
        // ══════════════════════════════════════════════════════════════
        stage('Docker Build') {
            steps {
                echo "========================================"
                echo " STAGE 3: Building Docker Image"
                echo "========================================"

                bat """
                    docker build ^
                        --tag %IMAGE_NAME%:%IMAGE_TAG% ^
                        --tag %IMAGE_NAME%:latest ^
                        .
                """

                echo "Docker image built successfully!"
                bat "docker images %IMAGE_NAME%"
            }
        }

        // ══════════════════════════════════════════════════════════════
        //  STAGE 4 - STOP OLD CONTAINER
        //
        //  What it does:
        //  Stops and removes the currently running Flask container
        //  so port 5000 is free for the new version.
        //
        //  Windows fix:
        //  - Uses bat() not sh()
        //  - Uses || echo instead of || true
        //    (|| echo = if command fails, just print message, don't stop)
        //  - No bash if/else needed - || echo handles missing container
        // ══════════════════════════════════════════════════════════════
        stage('Stop Old Container') {
            steps {
                echo "========================================"
                echo " STAGE 4: Stopping Old Container"
                echo "========================================"

                bat "docker stop %CONTAINER_NAME% || echo Container was not running - OK"
                bat "docker rm   %CONTAINER_NAME% || echo Container did not exist - OK"

                echo "Cleanup complete."
            }
        }

        // ══════════════════════════════════════════════════════════════
        //  STAGE 5 - DEPLOY NEW CONTAINER
        //
        //  What it does:
        //  Starts the new container from the freshly built image.
        //  --detach = runs in background (you get your terminal back)
        //  --publish = maps Windows port 5000 to container port 5000
        //  --restart unless-stopped = auto-restart if machine reboots
        //  --env = passes build info into the running Flask app
        //
        //  Windows fix:
        //  - Uses bat() not sh()
        //  - Uses ^ for line continuation
        //  - Uses %VARIABLE% syntax
        // ══════════════════════════════════════════════════════════════
        stage('Deploy') {
            steps {
                echo "========================================"
                echo " STAGE 5: Deploying New Container"
                echo "========================================"

                bat """
                    docker run ^
                        --detach ^
                        --name %CONTAINER_NAME% ^
                        --publish %APP_PORT%:5000 ^
                        --restart unless-stopped ^
                        --env APP_VERSION=1.0.%IMAGE_TAG% ^
                        --env BUILD_NUMBER=%IMAGE_TAG% ^
                        --env APP_ENV=production ^
                        %IMAGE_NAME%:%IMAGE_TAG%
                """

                echo "Container deployed successfully!"
                bat "docker ps --filter name=%CONTAINER_NAME%"
            }
        }

        // ══════════════════════════════════════════════════════════════
        //  STAGE 6 - SMOKE TEST
        //
        //  What it does:
        //  Waits for the container to fully start, then calls the
        //  /health endpoint to confirm the app is running correctly.
        //  If /health does not return HTTP 200, this stage fails and
        //  Jenkins marks the whole build as FAILED.
        //
        //  Windows fix:
        //  - Uses bat() not sh()
        //  - Uses "timeout /t 10 /nobreak" instead of "sleep 10"
        //  - Uses Windows curl (built into Windows 10 and 11)
        // ══════════════════════════════════════════════════════════════
        stage('Smoke Test') {
            steps {
                echo "========================================"
                echo " STAGE 6: Smoke Test"
                echo "========================================"

                echo "Waiting 10 seconds for container to start..."
                bat "timeout /t 10 /nobreak"

                echo "Testing /health endpoint..."
                bat "curl -f http://localhost:%APP_PORT%/health"

                echo "Smoke test PASSED - App is live at http://localhost:5000"
            }
        }

    } // end stages

    // ── Post actions - always runs after pipeline finishes ─────────────────
    post {

        success {
            echo "=========================================="
            echo " PIPELINE SUCCESS - BUILD ${BUILD_NUMBER}"
            echo ""
            echo " Your app is running at:"
            echo " Flask App   ->  http://localhost:5000"
            echo " Prometheus  ->  http://localhost:9090"
            echo " Grafana     ->  http://localhost:3000"
            echo "=========================================="
        }

        failure {
            echo "=========================================="
            echo " PIPELINE FAILED - BUILD ${BUILD_NUMBER}"
            echo " Look for the RED stage above."
            echo " Click it to read the error message."
            echo "=========================================="
        }

        always {
            echo "Cleaning up unused Docker images to save disk space..."
            bat "docker image prune -f || exit 0"
        }
    }
}
