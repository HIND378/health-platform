# Guide de déploiement — Health Platform

## Stratégie recommandée (gratuit / étudiant)

| Composant | Plateforme gratuite | Alternative |
|---|---|---|
| Frontend Next.js | **Vercel** (Hobby) | Netlify, Cloudflare Pages |
| API FastAPI | **Render** (Free) ou **Railway** ($5 crédit) | Fly.io, PythonAnywhere |
| PostgreSQL | **Neon** (Free 0.5 GB) ou **Supabase** (Free) | Aiven, ElephantSQL |
| MongoDB | **MongoDB Atlas** (Free M0) | — |
| Redis | **Upstash** (Free) | Redis Cloud Free |
| Keycloak | **Render/Railway** (contourner : auth JWT maison déjà en place) | — |
| Monitoring | **UptimeRobot** + Grafana Cloud Free | — |

> Le projet utilise déjà une auth JWT maison (`/auth/login`) — Keycloak est
> optionnel. Tu peux déployer sans Keycloak pour simplifier.

## Déploiement pas à pas

### 1. Base de données PostgreSQL (Neon — gratuit)

1. Va sur https://neon.tech → Sign up (GitHub)
2. Crée un projet → récupère la `DATABASE_URL` (format : `postgresql://user:pass@host/db?sslmode=require`)
3. Dans `.env` : `DATABASE_URL=<url neon>`

### 2. API FastAPI (Render — gratuit)

1. Va sur https://render.com → New → Web Service → connecte ton repo GitHub
2. Configuration :
   - **Root Directory** : `services`
   - **Runtime** : Python 3
   - **Build Command** : `pip install -r requirements.txt`
   - **Start Command** : `uvicorn main:app --host 0.0.0.0 --port $PORT`
3. **Environment Variables** : ajoute toutes les vars de `.env.example`
   - `DATABASE_URL` = URL Neon
   - `JWT_SECRET` = une longue chaîne aléatoire
   - `GROQ_API_KEY`, `RESEND_API_KEY` = tes clés
4. Deploy → tu obtiens `https://health-api.onrender.com`

> ⚠️ Le tier gratuit Render s'endort après 15 min d'inactivité (cold start ~30s).

### 3. Frontend Next.js (Vercel — gratuit)

1. Va sur https://vercel.com → Import Project → ton repo
2. **Root Directory** : `frontend/myapp`
3. **Environment Variables** :
   - `NEXT_PUBLIC_API_BASE_URL` = `https://health-api.onrender.com`
4. Deploy → tu obtiens `https://health-platform.vercel.app`

### 4. MongoDB (Atlas — gratuit)

1. https://mongodb.com/atlas → Create cluster (M0 Free)
2. Crée un user + whitelist `0.0.0.0/0` (ou IPs Render)
3. `MONGODB_URI=mongodb+srv://user:pass@cluster.mongodb.net/healthplatform`

### 5. Redis (Upstash — gratuit)

1. https://upstash.com → Create Database (Free)
2. `REDIS_URL=rediss://default:xxx@xxx.upstash.io:6379`

## Variables d'environnement finales

```env
# Backend (Render)
DATABASE_URL=postgresql://...neon...
JWT_SECRET=<genere_une_cle_aleatoire_64_chars>
JWT_EXPIRES_IN=7d
GROQ_API_KEY=gsk_...
RESEND_API_KEY=re_...
MONGODB_URI=mongodb+srv://...
REDIS_URL=rediss://...

# Frontend (Vercel)
NEXT_PUBLIC_API_BASE_URL=https://health-api.onrender.com
```

## Domaine personnalisé (optionnel)

- **Vercel** : Domains → ajoute ton domaine → configure DNS (CNAME → cname.vercel-dns.com)
- **Render** : Settings → Custom Domain → ajoute CNAME

## CI/CD

Le fichier `.github/workflows/ci.yml` teste automatiquement backend + frontend
à chaque push sur `main`/`dev`. Pour déployer automatiquement :

- **Vercel** : déploiement auto à chaque push sur `main`
- **Render** : déploiement auto si "Auto-Deploy" activé

## Checklist avant mise en production

- [ ] `JWT_SECRET` = valeur aléatoire forte (pas la valeur d'exemple)
- [ ] `DATABASE_URL` pointe vers Neon/Supabase (pas localhost)
- [ ] CORS autorise uniquement ton domaine Vercel (pas `*`)
- [ ] `RESEND_API_KEY` configuré pour les emails
- [ ] `GROQ_API_KEY` configuré pour l'IA
- [ ] Tests CI verts sur GitHub
- [ ] `.env` jamais commité (vérifier `.gitignore`)
