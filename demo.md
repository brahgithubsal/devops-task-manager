# DevOps Task Manager — Demo Runbook (Windows / PowerShell)

Every command needed to start, test, monitor, build with Jenkins and stop the project on this PC.
Run everything from **PowerShell** in `C:\INNOTWIST\webapp` unless noted.

| Service | URL | Notes |
|---|---|---|
| Frontend (Angular + nginx) | http://localhost:4200 | |
| Backend API (Flask) | http://localhost:5050/api/health | default 5000 is used by another project |
| Backend metrics | http://localhost:5050/metrics | Prometheus format |
| PostgreSQL | localhost:5433 | default 5432 is used by the native PostgreSQL service |
| Prometheus | http://localhost:9091 | default 9090 is used by another stack |
| Grafana | http://localhost:3002 | admin / admin (from docker-compose.monitoring.yml) |
| Node Exporter | http://localhost:9100/metrics | |
| Jenkins | http://localhost:8085 | container `jenkins-bootcamp` |

---

## 0. Go to the project

```powershell
cd C:\INNOTWIST\webapp
```

## 1. Start Docker Desktop

```powershell
Start-Process "$env:LOCALAPPDATA\Programs\DockerDesktop\Docker Desktop.exe"
```

Wait until the engine answers (prints a version number):

```powershell
docker info --format '{{.ServerVersion}}'
```

### 1b. Only if Docker Desktop crashes at startup ("sailor-ingest.sock" / "engine.sock" error)

Never click **Reset to factory defaults** (it deletes all volumes). Instead:

```powershell
Get-Process | Where-Object ProcessName -match '^(Docker Desktop|com\.docker\..*)$' | Stop-Process -Force
```

```powershell
$ts = Get-Date -Format 'yyyyMMdd-HHmmss'; foreach ($d in "$env:LOCALAPPDATA\Docker\run", "$env:LOCALAPPDATA\docker-secrets-engine") { if (Test-Path $d) { Rename-Item $d ("$(Split-Path $d -Leaf)-stale-$ts") } }
```

```powershell
Start-Process "$env:LOCALAPPDATA\Programs\DockerDesktop\Docker Desktop.exe"
```

## 2. Check environment and ports

`.env` must exist (copy the template only if it is missing — never overwrite it):

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

See which ports are already taken:

```powershell
Get-NetTCPConnection -State Listen | Where-Object LocalPort -in 4200,5000,5050,5432,5433,9090,9091,3000,3002,9100 | Select-Object LocalPort,OwningProcess
```

```powershell
docker ps --format 'table {{.Names}}\t{{.Status}}\t{{.Ports}}'
```

## 3. Set the host ports (every new PowerShell window)

The compose files use `${VAR:-default}`, so these only change the host side:

```powershell
$env:BACKEND_PORT='5050'; $env:POSTGRES_HOST_PORT='5433'; $env:PROMETHEUS_PORT='9091'; $env:GRAFANA_PORT='3002'
```

## 4. Validate the Compose configuration

```powershell
docker compose -f docker-compose.yml -f docker-compose.monitoring.yml config --quiet; if ($?) { 'CONFIG OK' }
```

## 5. Build the images

```powershell
docker compose build
```

## 6. Start the application (frontend + backend + PostgreSQL)

```powershell
docker compose up -d
```

```powershell
docker compose ps
```

## 7. Start the monitoring stack (Prometheus + Grafana + Node Exporter + cAdvisor)

```powershell
docker compose -f docker-compose.yml -f docker-compose.monitoring.yml up -d
```

```powershell
docker compose -f docker-compose.yml -f docker-compose.monitoring.yml ps
```

---

## 8. Verify PostgreSQL

```powershell
"\dt`nselect id, title, status from tasks order by id;" | docker compose exec -T postgres sh -c 'psql -U $POSTGRES_USER -d $POSTGRES_DB'
```

Expected: table `tasks` with the 5 seed rows from `database/init.sql`.

## 9. Verify backend and frontend

```powershell
Invoke-RestMethod http://localhost:5050/api/health
```

```powershell
Invoke-RestMethod http://localhost:4200/api/health
```

The second call goes through nginx in the frontend container → proves frontend ↔ backend communication.

```powershell
Start-Process http://localhost:4200
```

## 10. CRUD test (through the frontend proxy)

List:

```powershell
Invoke-RestMethod http://localhost:4200/api/tasks | Format-Table id,title,status
```

Create:

```powershell
$t = Invoke-RestMethod -Method Post -Uri http://localhost:4200/api/tasks -ContentType 'application/json' -Body '{"title":"Demo task","description":"created from demo.md"}'; $t
```

Read:

```powershell
Invoke-RestMethod "http://localhost:4200/api/tasks/$($t.id)"
```

Update:

```powershell
Invoke-RestMethod -Method Put -Uri "http://localhost:4200/api/tasks/$($t.id)" -ContentType 'application/json' -Body '{"title":"Demo task (updated)","description":"updated","status":"in_progress"}'
```

Validation (expects HTTP 400 "Title is required"):

```powershell
try { Invoke-RestMethod -Method Post -Uri http://localhost:5050/api/tasks -ContentType 'application/json' -Body '{}' } catch { $_.Exception.Response.StatusCode.value__ }
```

## 11. Persistence test (data survives restarts)

Keep the demo task, then:

```powershell
docker compose restart
```

```powershell
Invoke-RestMethod "http://localhost:4200/api/tasks/$($t.id)"
```

Recreate the containers (volumes are kept because there is **no** `-v`):

```powershell
docker compose down
```

```powershell
docker compose -f docker-compose.yml -f docker-compose.monitoring.yml up -d
```

```powershell
Invoke-RestMethod "http://localhost:4200/api/tasks/$($t.id)"
```

Delete the demo task (expect "Task deleted successfully", then a 404):

```powershell
Invoke-RestMethod -Method Delete -Uri "http://localhost:4200/api/tasks/$($t.id)"
```

```powershell
try { Invoke-RestMethod "http://localhost:4200/api/tasks/$($t.id)" } catch { $_.Exception.Response.StatusCode.value__ }
```

## 12. Prometheus — all targets must be UP

```powershell
(Invoke-RestMethod http://localhost:9091/api/v1/targets).data.activeTargets | Select-Object @{n='job';e={$_.labels.job}},health,lastError | Format-Table
```

Expected: `prometheus`, `backend`, `node-exporter`, `cadvisor` → `up`.

```powershell
Start-Process http://localhost:9091/targets
```

## 13. Grafana — datasource and dashboard

```powershell
$g = @{ Authorization = 'Basic ' + [Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes('admin:admin')) }
```

```powershell
Invoke-RestMethod http://localhost:3002/api/health
```

```powershell
Invoke-RestMethod http://localhost:3002/api/search?type=dash-db -Headers $g | Select-Object title,url
```

Open the dashboard (login admin / admin):

```powershell
Start-Process http://localhost:3002/d/devops-task-manager
```

## 14. Backend unit tests (same as the Jenkins "Backend Tests" stage)

```powershell
.\venv\Scripts\python.exe -m pip install -r backend\requirements.txt
```

```powershell
cd backend; ..\venv\Scripts\python.exe -m pytest tests/ -v --tb=short; cd ..
```

Expected: 12 passed.

---

## 15. Jenkins pipeline (container `jenkins-bootcamp`, http://localhost:8085)

Start Jenkins if it is stopped:

```powershell
docker start jenkins-bootcamp
```

Check the build tools inside the agent (needed by the Jenkinsfile):

```powershell
docker exec jenkins-bootcamp sh -c 'python --version; node --version; npm --version; docker --version'
```

If any are missing (e.g. after the container was recreated), install them:

```powershell
docker exec -u root jenkins-bootcamp sh -c 'apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends python-is-python3 python3-venv python3-pip nodejs npm'
```

One-time setup in the Jenkins UI (done by you, not scripted):

1. **Manage Jenkins → Credentials → Global → Add Credentials**
   - Secret text, ID `docker-username` = your Docker Hub username
   - Username with password, ID `dockerhub-creds` = Docker Hub username + access token
2. **New Item → `devops-task-manager` → Pipeline → Pipeline script from SCM → Git**
   - Repository URL `https://github.com/brahgithubsal/devops-task-manager.git`, branch `*/main`, script path `Jenkinsfile`
3. Docker Build stage uses the global env var `DOCKER_HOST=tcp://host.docker.internal:2375`
   (Docker Desktop → Settings → General → "Expose daemon on tcp://localhost:2375 without TLS").
   ⚠️ Disable that option when you are not running the lab.

Run: open the job and click **Build Now**.

```powershell
Start-Process http://localhost:8085/job/devops-task-manager/
```

Read the result of the last build from PowerShell:

```powershell
docker exec jenkins-bootcamp sh -c 'cd /var/jenkins_home/jobs/devops-task-manager/builds; n=$(ls | grep -E ^[0-9]+$ | sort -n | tail -1); echo Build $n; grep -e Finished: -e skipped $n/log'
```

Images produced by the pipeline:

```powershell
docker images --format '{{.Repository}}:{{.Tag}}  {{.CreatedSince}}' | Select-String devops-task-manager
```

Note: **Push to Registry** is skipped in a plain Pipeline job (`when { branch 'main' }` only matches in a Multibranch Pipeline).

---

## 16. Continuous Deployment to Minikube (Jenkins stage "Deploy to Minikube")

Flow: `git push` → Jenkins CI (tests, builds, push to Docker Hub as `azizbk9/...:<BUILD_NUMBER>`) → **Deploy to Minikube**
(renders `k8s/*.yaml` with that image tag, `kubectl apply`, waits for the rollouts, runs a smoke test).
The unique tag per build forces Kubernetes to pull the new image. The stage only runs on `main` and only if all earlier stages passed.

One-time Jenkins-side setup (already done on this PC; redo only if the `jenkins-bootcamp` container is recreated):

```powershell
minikube start
```

```powershell
docker exec -u root jenkins-bootcamp sh -c 'DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends kubernetes-client'
```

```powershell
docker network connect minikube jenkins-bootcamp
```

Kubeconfig for Jenkins (kept in the `jenkins_home` volume at `/var/jenkins_home/.kube/minikube-config`, never in the repo):

```powershell
kubectl config view --raw --minify --flatten --context=minikube | ForEach-Object { $_ -replace 'server: https://127\.0\.0\.1:\d+','server: https://192.168.49.2:8443' } | Set-Content -Encoding ascii $env:TEMP\minikube-kc.yaml
```

```powershell
docker exec jenkins-bootcamp mkdir -p /var/jenkins_home/.kube
```

```powershell
docker cp $env:TEMP\minikube-kc.yaml jenkins-bootcamp:/var/jenkins_home/.kube/minikube-config; Remove-Item $env:TEMP\minikube-kc.yaml
```

Trigger a deployment: commit and push to `main`, then **Build Now** in Jenkins (or let a webhook/poll do it).

Verify:

```powershell
kubectl -n devops-task-manager get deploy,statefulset,pods,svc
```

```powershell
kubectl -n devops-task-manager get deploy -o custom-columns=NAME:.metadata.name,IMAGE:.spec.template.spec.containers[0].image
```

Open the app (keep this window open; it prints the URL):

```powershell
minikube service frontend-service -n devops-task-manager
```

Check the API through the cluster and the database:

```powershell
kubectl -n devops-task-manager exec deploy/frontend -- wget -qO- http://127.0.0.1/api/health
```

```powershell
kubectl -n devops-task-manager exec postgres-0 -- psql -U taskuser -d taskmanager -c "select id,title,status from tasks;"
```

Roll back to the previous image if a deployment is bad:

```powershell
kubectl -n devops-task-manager rollout undo deployment/backend
```

Remove the Kubernetes app (does not touch Compose or other namespaces):

```powershell
kubectl delete namespace devops-task-manager
```

Dry-run validation only (no changes):

```powershell
kubectl apply --dry-run=client -f k8s/
```

```powershell
minikube stop
```

---

## 17. Logs and troubleshooting

```powershell
docker compose -f docker-compose.yml -f docker-compose.monitoring.yml logs --tail 50 backend
```

```powershell
docker compose -f docker-compose.yml -f docker-compose.monitoring.yml logs --tail 50 frontend
```

```powershell
docker compose -f docker-compose.yml -f docker-compose.monitoring.yml logs --tail 50 grafana
```

## 18. Stop the project

Stop (keeps containers, volumes and data):

```powershell
docker compose -f docker-compose.yml -f docker-compose.monitoring.yml stop
```

Remove containers but **keep** the data volumes:

```powershell
docker compose -f docker-compose.yml -f docker-compose.monitoring.yml down
```

> Never add `-v` to `down` and never run `docker system prune` — that deletes the PostgreSQL, Prometheus and Grafana data.
