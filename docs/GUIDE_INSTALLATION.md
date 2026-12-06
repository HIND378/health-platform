# Guide d'installation et d'exécution — Health Platform

## Prérequis

| Outil | Version | Lien |
|---|---|---|
| Python | **3.11 ou 3.12** (3.13+ non supporté : pas de wheel `psycopg2-binary`) | https://python.org |
| Node.js | 20 LTS | https://nodejs.org |
| Docker Desktop | dernière version | https://docker.com |
| Git | — | https://git-scm.com |

> ⚠️ **Important** : Python 3.15 (version actuelle de ta machine) ne permet pas
> d'installer `psycopg2-binary`. Installe Python 3.12 en parallèle et utilise-le
> pour le backend, ou utilise Docker (recommandé).

## Option A — Tout avec Docker (recommandé)

```powershell
# 1. Cloner le projet
git clone <url-du-repo>
cd health-platform

# 2. Créer le fichier .env à la racine
copy .env.example .env
# Puis éditer .env : mettre tes vraies clés (RESEND_API_KEY, GROQ_API_KEY...)

# 3. Lancer toute la stack
docker compose up --build
```

Services démarrés :

| Service | URL | Identifiants |
|---|---|---|
| Frontend | http://localhost:3000 | — |
| API FastAPI | http://localhost:8000/docs | — |
| PostgreSQL | localhost:5432 | hpuser / hppassword123 |
| MongoDB | localhost:27017 | hpuser / hppassword123 |
| Redis | localhost:6379 | — |
| Keycloak | http://localhost:8080 | admin / admin123 |
| Grafana | http://localhost:3001 | admin / grafana123 |
| Prometheus | http://localhost:9090 | — |
| Uptime Kuma | http://localhost:3333 | — |
| Gateway nginx | http://localhost:80 | — |

## Option B — Développement local (sans Docker)

### 1. Backend

```powershell
cd services
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Créer .env dans services/ (ou à la racine)
# DATABASE_URL=postgresql://hpuser:hppassword123@localhost:5432/healthplatform
# JWT_SECRET=une_cle_aleatoire_longue
# GROQ_API_KEY=gsk_...

uvicorn main:app --reload --port 8000
```

### 2. Frontend

```powershell
cd frontend\myapp
npm install
# Créer .env.local :
# NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
npm run dev
```

Le frontend tourne sur http://localhost:3000.

### 3. Base de données

```powershell
# Démarrer seulement postgres + mongo + redis
docker compose up postgres mongodb redis -d
```

## Comptes de test

Crée un compte via l'interface d'inscription, ou insère directement en base :

```sql
-- Super admin (à adapter selon ton schéma users)
INSERT INTO users (email, password_hash, role) VALUES ('admin@test.com', '<hash>', 'superadmin');
```

## Vérification rapide

```powershell
# Backend OK ?
curl http://localhost:8000/docs

# Frontend OK ?
curl http://localhost:3000
```

## Problèmes fréquents

| Problème | Solution |
|---|---|
| `No module named 'psycopg2'` | Utilise Python 3.11/3.12, pas 3.15 |
| `lucide-react` introuvable | `npm install` dans `frontend/myapp` |
| Erreurs CORS | Vérifie `NEXT_PUBLIC_API_BASE_URL` dans `.env.local` |
| 401 sur les API | Le token JWT expire après 7j — reconnecte-toi |
| Modèles ML introuvables | Les `.pkl` sont dans `services/` — ne pas les déplacer |
