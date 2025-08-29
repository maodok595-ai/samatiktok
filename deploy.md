# Guide de Déploiement sur Render

## 📋 Étapes de Déploiement

### 1. Préparation du Projet

Votre application est maintenant prête avec :
- ✅ SQLAlchemy intégré avec PostgreSQL
- ✅ Base de données avec modèles pour enregistrer les traitements
- ✅ Statistiques d'utilisation
- ✅ Audio inclus et optimisations anti-détection TikTok
- ✅ Fichiers de configuration Render (render.yaml, Dockerfile)

### 2. Déploiement sur Render

#### Option A: Via GitHub (Recommandé)

1. **Pousser le code vers GitHub :**
```bash
git init
git add .
git commit -m "Initial commit - TikTok Video Generator with SQLAlchemy"
git remote add origin https://github.com/VOTRE-USERNAME/tiktok-generator.git
git push -u origin main
```

2. **Créer le service sur Render :**
   - Aller sur https://render.com
   - Connecter votre compte GitHub
   - Nouveau → Web Service
   - Sélectionner votre repository
   - Nom : `tiktok-video-generator`
   - Environment : `Python 3`
   - Build Command : `pip install -r requirements.txt`
   - Start Command : `python main.py`

#### Option B: Déploiement Direct

1. **Installer Render CLI :**
```bash
npm install -g @render/cli
render login
```

2. **Déployer :**
```bash
render deploy
```

### 3. Configuration Base de Données

1. **Créer la base PostgreSQL :**
   - Dashboard Render → New → PostgreSQL
   - Nom : `tiktok-generator-db`
   - Noter l'URL de connexion

2. **Variables d'environnement :**
   - `DATABASE_URL` : URL PostgreSQL de Render
   - `PORT` : 5000
   - `PYTHONPATH` : .

### 4. Post-Déploiement

Après le déploiement, l'application sera accessible à :
`https://tiktok-video-generator.onrender.com`

#### Endpoints disponibles :
- `/` - Interface utilisateur
- `/api/stats` - Statistiques d'utilisation
- `/api/database-info` - Info base de données
- `/api/process-video` - Traitement vidéo

## 🛠 Commandes Utiles

### Logs en temps réel :
```bash
render logs --service-id=VOTRE-SERVICE-ID --follow
```

### Redémarrage du service :
```bash
render restart --service-id=VOTRE-SERVICE-ID
```

### Mise à jour :
```bash
git add .
git commit -m "Update"
git push origin main
# Render redéploiera automatiquement
```

## 📊 Fonctionnalités Déployées

- **Traitement vidéo optimisé TikTok** avec audio original
- **Anti-détection** - Filtres spéciaux pour éviter les blocages
- **Base de données PostgreSQL** pour persistance
- **Statistiques utilisateur** et historique des traitements
- **Interface française** responsive
- **Gestion d'erreurs** robuste
- **Nettoyage automatique** des fichiers

## 🔧 Configuration Avancée

Pour personnaliser :
1. Modifier `render.yaml` pour les ressources
2. Ajuster `DATABASE_URL` pour autre base
3. Configurer domaine personnalisé dans Render
4. Ajouter monitoring avec variables d'environnement

L'application est prête pour la production ! 🚀