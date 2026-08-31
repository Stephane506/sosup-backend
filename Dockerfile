# Utilisation d'une image Python légère officielle
FROM python:3.11-slim

# Définition du dossier de travail dans le conteneur
WORKDIR /app

# Installation des dépendances système requises pour PostgreSQL et l'optimisation réseau
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Copie d'abord le fichier de dépendances pour optimiser le cache Docker
COPY requirements.txt .

# Installation des paquets configurés dans votre pip freeze
RUN pip install --no-cache-dir -r requirements.txt

# Copie de l'intégralité du code de votre backend
COPY . .

# Railway injecte automatiquement une variable d'environnement PORT (généralement 8080 ou 8000)
# On configure Uvicorn pour écouter sur le port imposé par la plateforme
CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}"]
