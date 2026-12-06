# Documentation technique — Health Platform

## Architecture

```
┌─────────────┐     ┌──────────────┐     ┌─────────────────┐
│  Frontend   │────▶│  API FastAPI │────▶│  PostgreSQL     │
│  Next.js 16 │     │  (services/) │     │  (patients,     │
│  React 19   │     │              │     │   medecins,     │
│  Tailwind   │     │  /auth       │     │   rendez-vous,  │
└─────────────┘     │  /patients   │     │   dossiers...)  │
                    │  /medecins   │     └─────────────────┘
                    │  /rendez-vous│     ┌─────────────────┐
                    │  /dossiers   │────▶│  MongoDB        │
                    │  /ordonnances│     │  (logs, cache)  │
                    │  /analyses   │     └─────────────────┘
                    │  /stats      │     ┌─────────────────┐
                    │  /predict    │────▶│  Redis          │
                    │  /symptoms   │     │  (sessions)     │
                    │  /summary    │     └─────────────────┘
                    └──────────────┘     ┌─────────────────┐
                                         │  Groq API       │
                                         │  (LLM resume)   │
                                         └─────────────────┘
```

## Stack technique

### Backend (`services/`)
- **FastAPI** — framework API async
- **SQLAlchemy** — ORM PostgreSQL
- **Pydantic** — validation des schémas
- **python-jose** — JWT (auth maison)
- **scikit-learn + joblib** — modèles ML (diabète, cardio)
- **Groq API** — résumés médicaux par LLM
- **Resend** — envoi d'emails (rappels RDV, ordonnances)

### Frontend (`frontend/myapp/`)
- **Next.js 16** — App Router, rendu statique
- **React 19** — hooks, state management local
- **TypeScript** — typage strict
- **TailwindCSS 4** — styling utilitaire
- **Lucide React** — icônes
- **date-fns** — formatage dates (locale FR)

### Infrastructure
- **Docker Compose** — orchestration locale (postgres, mongo, redis, keycloak, nginx, prometheus, grafana)
- **Nginx** — gateway reverse proxy (port 80)
- **Prometheus + Grafana** — monitoring
- **Uptime Kuma** — healthchecks

## Base de données

### Tables principales (PostgreSQL)

| Table | Champs clés | Relations |
|---|---|---|
| `users` | id, email, password_hash, role | — |
| `patients` | id, user_id, nom, prenom, date_naissance, groupe_sanguin | → users |
| `medecins` | id, user_id, specialite, numero_ordre | → users |
| `rendez_vous` | id, patient_id, medecin_id, date_heure, motif, statut | → patients, medecins |
| `dossiers_medicaux` | id, patient_id, medecin_id, diagnostic, antecedents | → patients, medecins |
| `ordonnances` | id, patient_id, medecin_id, medicaments, date_debut, date_fin | → patients, medecins |
| `resultats_analyses` | id, patient_id, medecin_id, type_analyse, valeur, date_resultat | → patients, medecins |

### Schémas Pydantic (`services/schemas/`)

Chaque entité a un schéma `Create`, `Update`, `Response` pour validation
automatique des requêtes/réponses FastAPI.

## Authentification

### Flux JWT maison

```
POST /auth/login {email, password}
  → vérifie hash bcrypt
  → retourne {access_token, token_type}

Client stocke token dans localStorage
  → envoie Authorization: Bearer <token> sur chaque requête
  → backend décode JWT, extrait sub (user_id), vérifie rôle
```

### Rôles

| Rôle | Accès |
|---|---|
| `superadmin` | Tout : patients, médecins, RDV, stats, suppression |
| `medecin` | Ses patients, dossiers, ordonnances, analyses, prédictions IA |
| `patient` | Ses propres données, RDV, analyses, prédictions |

### Endpoints protégés

```python
# Exemple : get_current_user dans dependencies.py
@router.get("/patients")
def list_patients(user: User = Depends(get_current_user)):
    if user.role not in ["superadmin", "medecin"]:
        raise HTTPException(403)
    ...
```

## API Endpoints

| Méthode | Route | Description | Auth |
|---|---|---|---|
| POST | `/auth/login` | Connexion | Non |
| POST | `/auth/register` | Inscription | Non |
| GET | `/patients` | Liste patients | admin/médecin |
| GET | `/patients/{id}` | Détail patient | admin/médecin |
| POST | `/patients` | Créer patient | admin |
| GET | `/medecins` | Liste médecins | admin |
| GET | `/rendez-vous` | Liste RDV | tous |
| POST | `/rendez-vous` | Créer RDV | patient |
| PATCH | `/rendez-vous/{id}` | Modifier statut | médecin/admin |
| GET | `/dossiers` | Dossiers médicaux | médecin/admin |
| POST | `/dossiers` | Créer dossier | médecin |
| GET | `/ordonnances` | Ordonnances | tous (filtré) |
| POST | `/ordonnances` | Créer ordonnance | médecin |
| GET | `/analyses` | Résultats analyses | tous (filtré) |
| POST | `/analyses` | Ajouter résultat | médecin |
| GET | `/stats` | Statistiques | admin |
| POST | `/predict/diabetes` | Prédiction diabète | tous |
| POST | `/predict/cardio` | Prédiction cardio | tous |
| POST | `/symptoms/analyze` | Analyse symptômes | tous |
| POST | `/summary` | Résumé dossier IA | médecin |

## Modèles ML

### Diabète (`diabetes_model.pkl`)
- **Algorithme** : RandomForestClassifier (200 arbres)
- **Features** : pregnancies, glucose, blood_pressure, skin_thickness, insulin, bmi, diabetes_pedigree, age
- **Entraînement** : `services/IAservice/IA-service/train_diabetes.py`
- **Données** : `services/data/diabetes.csv` (Pima Indians)

### Cardiovasculaire (`cardio_model.pkl`)
- **Algorithme** : GradientBoostingClassifier (150 estimateurs)
- **Features** : age, sex, cp, trestbps, chol, fbs, restecg, thalach, exang, oldpeak, slope, ca, thal
- **Entraînement** : `services/IAservice/IA-service/train_cardio.py`
- **Données** : `services/data/heart.csv` (UCI Heart Disease)

### Prédiction
```python
# services/api/predict.py
model = joblib.load("diabetes_model.pkl")
prob = model.predict_proba([features])[0][1]
risk = "high" if prob > 0.7 else "medium" if prob > 0.4 else "low"
```

## Frontend — Structure des routes

```
app/
├── login/page.tsx              # Connexion
├── dashboard/
│   ├── admin/
│   │   ├── page.tsx            # Dashboard admin
│   │   ├── patients/           # Gestion patients
│   │   ├── medecins/           # Gestion médecins
│   │   ├── rendez-vous/        # Tous les RDV
│   │   └── statistiques/       # Stats + graphiques
│   ├── medecin/
│   │   ├── page.tsx            # Dashboard médecin
│   │   ├── patients/           # Ses patients
│   │   ├── dossiers/           # Dossiers médicaux
│   │   ├── ordonnances/        # Ordonnances
│   │   ├── analyses/           # Résultats analyses
│   │   ├── rendez-vous/        # Ses RDV
│   │   ├── predict/            # Prédictions IA
│   │   ├── symptoms/           # Analyse symptômes
│   │   └── ia/                 # Assistant IA (chat + résumé)
│   └── patient/
│       ├── page.tsx            # Dashboard patient
│       ├── rendez-vous/        # Ses RDV
│       ├── dossiers/           # Son dossier
│       ├── ordonnances/        # Ses ordonnances
│       ├── analyses/           # Ses analyses
│       ├── predict/            # Auto-évaluation IA
│       └── symptoms/           # Auto-analyse symptômes
```

## Composants réutilisables

| Composant | Fichier | Usage |
|---|---|---|
| `Sidebar` | `components/Sidebar.tsx` | Navigation latérale par rôle |
| `PageHeader` | `components/PageHeader.tsx` | Titre + sous-titre + actions |
| `Modal` | `components/Modal.tsx` | Fenêtre modale générique |
| `StatusBadge` | `components/StatusBadge.tsx` | Badge coloré par statut |
| `RiskMeter` | `components/RiskMeter.tsx` | Jauge circulaire risque IA |
| `EmptyState` | `components/Emptystate.tsx` | État vide avec icône |

## API Client (`lib/api-client.ts`)

```typescript
// Toutes les requêtes passent par apiFetch()
// - Ajoute automatiquement Authorization: Bearer <token>
// - Gère les erreurs HTTP
// - BASE_URL depuis NEXT_PUBLIC_API_BASE_URL

export const patientsApi = {
  list: () => apiFetch("/patients"),
  get: (id) => apiFetch(`/patients/${id}`),
  create: (data) => apiFetch("/patients", { method: "POST", body: JSON.stringify(data) }),
};
```

## Variables d'environnement

### Backend (`.env` à la racine ou `services/.env`)

```env
DATABASE_URL=postgresql://user:pass@host:5432/db
JWT_SECRET=<64_chars_aleatoires>
JWT_EXPIRES_IN=7d
GROQ_API_KEY=gsk_...
RESEND_API_KEY=re_...
MONGODB_URI=mongodb://...
REDIS_URL=redis://...
```

### Frontend (`frontend/myapp/.env.local`)

```env
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
```

## Sécurité

- **JWT** : secret depuis env var, expiration 7j
- **CORS** : origines explicites (pas `*` avec credentials)
- **RBAC** : chaque endpoint vérifie le rôle via `Depends(get_current_user)`
- **Validation** : Pydantic schemas sur toutes les entrées
- **Mots de passe** : hashés avec bcrypt
- **Secrets** : jamais dans le code, toujours dans `.env`

## Tests

### Backend
```powershell
cd services
python -m compileall .          # Syntaxe
python -c "import main"         # Import check
```

### Frontend
```powershell
cd frontend/myapp
npm run build                   # Build de production
npm run lint                    # ESLint
```

### CI (GitHub Actions)
- `.github/workflows/ci.yml` : compile Python + build Next.js à chaque push

## Déploiement

Voir `docs/GUIDE_DEPLOIEMENT.md` pour le guide complet (Vercel + Render + Neon).
