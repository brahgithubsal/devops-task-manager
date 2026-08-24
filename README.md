# DevOps Task Manager — End-to-End DevOps Project

> Projet final du Bootcamp DevOps Engineering — Pipeline complet du code source à la production.

## 🏗️ Architecture

```
┌─────────────────────┐
│   Angular Frontend  │
│      Port 4200      │
└──────────┬──────────┘
           │ HTTP REST
           ▼
┌─────────────────────┐
│   Python Backend    │
│ Flask REST API      │
│      Port 5000      │
└──────────┬──────────┘
           │ SQL
           ▼
┌─────────────────────┐
│     PostgreSQL      │
│      Port 5432      │
└─────────────────────┘
```

## 📁 Structure du Projet

```
devops-task-manager/
├── frontend/          # Angular 19 application
├── backend/           # Flask REST API (Python)
├── database/          # PostgreSQL init scripts
├── k8s/               # Kubernetes manifests
├── monitoring/        # Prometheus + Grafana configuration
├── docker-compose.yml # Orchestration locale
├── docker-compose.monitoring.yml
├── Jenkinsfile        # Pipeline CI/CD
├── .env.example       # Variables d'environnement template
└── .gitignore
```

## 🚀 Démarrage Rapide

### Prérequis
- Docker & Docker Compose
- Git

### Lancement avec Docker Compose

```bash
# 1. Cloner le repository
git clone <repo-url> devops-task-manager
cd devops-task-manager

# 2. Configurer l'environnement
cp .env.example .env

# 3. Démarrer l'application
docker compose up --build -d

# 4. Vérifier les services
docker compose ps
```

### Accès
| Service    | URL                          |
|------------|------------------------------|
| Frontend   | http://localhost:4200         |
| Backend    | http://localhost:5000         |
| Health     | http://localhost:5000/api/health |

### Monitoring (optionnel)

```bash
docker compose -f docker-compose.yml -f docker-compose.monitoring.yml up -d
```

| Service    | URL                          |
|------------|------------------------------|
| Prometheus | http://localhost:9090         |
| Grafana    | http://localhost:3000 (admin/admin) |

## 📡 API Endpoints

| Méthode | Endpoint           | Description           |
|---------|--------------------|-----------------------|
| GET     | /api/health        | Health check          |
| GET     | /api/tasks         | Lister les tâches     |
| GET     | /api/tasks/:id     | Détail d'une tâche    |
| POST    | /api/tasks         | Créer une tâche       |
| PUT     | /api/tasks/:id     | Modifier une tâche    |
| DELETE  | /api/tasks/:id     | Supprimer une tâche   |

## 🧪 Tests

```bash
cd backend
python -m venv venv
source venv/bin/activate    # Linux/macOS
# .\venv\Scripts\activate   # Windows
pip install -r requirements.txt
pytest tests/ -v
```

## 🐳 Pipeline DevOps

```
Code → GitHub → CI/CD → Tests → Docker Build → Registry → Kubernetes → Monitoring
```

## 📜 Licence

Projet pédagogique — Bootcamp DevOps Engineering — Innotwist Centre
