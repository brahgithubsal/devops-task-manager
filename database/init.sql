-- ============================================================
-- DevOps Task Manager — PostgreSQL Initialization Script
-- This script is mounted into the postgres container and runs
-- automatically on first startup.
-- ============================================================

CREATE TABLE IF NOT EXISTS tasks (
    id SERIAL PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    description TEXT DEFAULT '',
    status VARCHAR(20) DEFAULT 'pending'
        CHECK (status IN ('pending', 'in_progress', 'completed')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Seed data for demonstration
INSERT INTO tasks (title, description, status) VALUES
    ('Configurer le pipeline CI/CD', 'Mettre en place Jenkins avec les stages de test et build', 'pending'),
    ('Dockeriser le backend Flask', 'Créer le Dockerfile multi-stage pour l''application Flask', 'in_progress'),
    ('Déployer sur Kubernetes', 'Créer les manifests K8s et déployer l''application sur le cluster', 'pending'),
    ('Configurer le monitoring', 'Installer Prometheus et Grafana pour la supervision', 'pending'),
    ('Écrire les tests unitaires', 'Compléter la suite de tests pytest pour l''API REST', 'completed');
