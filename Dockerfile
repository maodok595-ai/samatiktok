# Dockerfile pour le déploiement sur Render
FROM python:3.11-slim

# Variables d'environnement
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PORT=5000

# Répertoire de travail
WORKDIR /app

# Installation des dépendances système pour FFmpeg et yt-dlp
RUN apt-get update && apt-get install -y \
    ffmpeg \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copie et installation des dépendances Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copie du code de l'application
COPY . .

# Création des dossiers nécessaires
RUN mkdir -p temp output static templates

# Exposition du port
EXPOSE $PORT

# Commande de démarrage
CMD ["python", "main.py"]