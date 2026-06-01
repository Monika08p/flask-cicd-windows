# Flask CI/CD Jenkins Project (Windows)

GitHub -> Jenkins -> Docker -> Prometheus -> Grafana

100% free. Runs on Windows. No cloud needed.

---

## Folder Structure

```
flask-cicd-windows/
├── app/
│   ├── app.py                 Flask application
│   ├── requirements.txt       Python packages
│   ├── test_app.py            Unit tests (pytest)
│   └── templates/
│       └── index.html         Web UI
├── prometheus/
│   ├── prometheus.yml         Scrape config
│   └── alert_rules.yml        Alert rules
├── grafana/
│   └── provisioning/
│       ├── datasources/       Auto-connects to Prometheus
│       └── dashboards/        Auto-loads dashboard
├── Dockerfile                 Multi-stage image build
├── .dockerignore
├── .gitignore
├── docker-compose.yml         Monitoring stack only
└── Jenkinsfile                Windows-compatible pipeline
```

---

## STEP 1 - Start Monitoring Stack

Open PowerShell in the project folder and run:

```powershell
docker compose up -d
```

Check it started:
```powershell
docker compose ps
```

You should see prometheus, grafana, node-exporter all running.

---

## STEP 2 - Start Jenkins

Run this in PowerShell (only need to do this ONCE):

```powershell
docker run -d `
  --name jenkins `
  --restart unless-stopped `
  -p 8080:8080 `
  -v jenkins_home:/var/jenkins_home `
  -v //var/run/docker.sock:/var/run/docker.sock `
  jenkins/jenkins:lts
```

Get the first-time setup password:
```powershell
docker exec jenkins cat /var/jenkins_home/secrets/initialAdminPassword
```

Open http://localhost:8080 in your browser.
Paste the password.
Click Install suggested plugins.
Create your admin username and password.
Click Save and Finish.

---

## STEP 3 - Push Project to GitHub

```powershell
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/YOUR_USERNAME/flask-cicd-windows.git
git branch -M main
git push -u origin main
```

Make sure your GitHub repository is PUBLIC.

---

## STEP 4 - Create Jenkins Pipeline

1. Open http://localhost:8080
2. Click New Item
3. Name it: flask-cicd-pipeline
4. Select Pipeline
5. Click OK
6. Scroll down to Pipeline section
7. Definition: Pipeline script from SCM
8. SCM: Git
9. Repository URL: https://github.com/YOUR_USERNAME/flask-cicd-windows.git
10. Branch: */main
11. Script Path: Jenkinsfile
12. Scroll up to Build Triggers
13. Check Poll SCM
14. Schedule: H/5 * * * *
15. Click Save
16. Click Build Now

---

## STEP 5 - Open Your URLs

After pipeline succeeds:

Flask App   ->  http://localhost:5000
Prometheus  ->  http://localhost:9090
Grafana     ->  http://localhost:3000

Grafana login: admin / admin123
Dashboard:     Dashboards -> Flask App -> Flask CI/CD Dashboard

---

## Test Auto Deploy

Make any small change to app.py, then:

```powershell
git add .
git commit -m "test auto deploy"
git push
```

Jenkins checks GitHub every 5 minutes and redeploys automatically.

---

## Stop Everything

```powershell
docker compose down
docker stop flask-app jenkins
docker rm flask-app jenkins
```

---

## Pipeline Stages Explained

Stage 1 Checkout      - Downloads latest code from GitHub
Stage 2 Unit Tests    - Runs pytest inside Docker (no Python needed on Windows)
Stage 3 Docker Build  - Builds new Flask Docker image
Stage 4 Stop Old      - Removes old running container
Stage 5 Deploy        - Starts new container on port 5000
Stage 6 Smoke Test    - Calls /health to confirm app is running

---

## Errors Fixed in This Version

Error 1 - Cannot run program sh
Fixed by replacing all sh() with bat() in Jenkinsfile.
Windows uses cmd.exe, not bash. bat() is the correct command.

Error 2 - pip is not recognized
Fixed by running Unit Tests INSIDE a Docker container (python:3.11-slim).
Python is available inside the container so you never need it on Windows.

Error 3 - Line continuation backslash
Fixed by replacing all backslash with caret ^ in bat blocks.
Windows batch uses ^ for multi-line commands, not backslash.

Error 4 - Variable syntax
Fixed by using %VARIABLE% inside bat blocks instead of ${VARIABLE}.
Windows cmd uses percent signs for variables.

Error 5 - sleep command not found
Fixed by replacing sleep 8 with timeout /t 10 /nobreak.
Windows equivalent of the Linux sleep command.

Error 6 - || true not valid on Windows
Fixed by replacing || true with || exit 0.
Windows equivalent that prevents pipeline failure on expected errors.
