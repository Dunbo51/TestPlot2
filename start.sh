#!/bin/bash

# Script de démarrage du bot Telegram

echo "🤖 Démarrage du Bot Telegram Actions..."

# Vérifier que l'environnement virtuel existe
if [ ! -d "venv" ]; then
    echo "❌ Environnement virtuel non trouvé."
    echo "📝 Création de l'environnement virtuel..."
    python3 -m venv venv
    echo "✅ Environnement virtuel créé"
fi

# Activer l'environnement virtuel
echo "🔧 Activation de l'environnement virtuel..."
source venv/bin/activate

# Vérifier que les dépendances sont installées
if ! pip show python-telegram-bot > /dev/null 2>&1; then
    echo "📦 Installation des dépendances..."
    pip install -r requirements.txt
    echo "✅ Dépendances installées"
fi

# Vérifier que le fichier .env existe
if [ ! -f ".env" ]; then
    echo "❌ Fichier .env non trouvé."
    echo "📝 Veuillez créer un fichier .env avec votre token Telegram."
    echo "   Copiez .env.example et ajoutez votre token."
    exit 1
fi

# Créer le répertoire data s'il n'existe pas
if [ ! -d "data" ]; then
    echo "📁 Création du répertoire data..."
    mkdir -p data
fi

# Lancer le bot
echo "🚀 Lancement du bot..."
python bot.py
