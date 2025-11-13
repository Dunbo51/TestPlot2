# Guide d'Installation

## Prérequis

- Python 3.8 ou supérieur
- pip (gestionnaire de paquets Python)
- Un compte Telegram
- Connexion Internet

## Étapes d'Installation

### 1. Cloner ou télécharger le projet

```bash
cd /home/alexandre/TestPlotus
```

### 2. Créer un environnement virtuel Python

L'environnement virtuel permet d'isoler les dépendances du projet.

```bash
python3 -m venv venv
```

### 3. Activer l'environnement virtuel

Sur Linux/MacOS :
```bash
source venv/bin/activate
```

Sur Windows :
```bash
venv\Scripts\activate
```

Vous devriez voir `(venv)` apparaître au début de votre ligne de commande.

### 4. Installer les dépendances

```bash
pip install -r requirements.txt
```

Cette commande installe :
- `python-telegram-bot` : Bibliothèque pour créer des bots Telegram
- `yfinance` : Bibliothèque pour récupérer les données Yahoo Finance
- `matplotlib` : Bibliothèque pour générer des graphiques
- `python-dotenv` : Bibliothèque pour gérer les variables d'environnement
- `pandas` : Bibliothèque pour manipuler les données

### 5. Créer votre bot Telegram

1. Ouvrez Telegram et recherchez **@BotFather**
2. Envoyez la commande `/newbot`
3. Suivez les instructions :
   - Choisissez un nom pour votre bot (ex: "Mon Bot Actions")
   - Choisissez un username (doit se terminer par "bot", ex: "monbot_actions_bot")
4. BotFather vous donnera un **token** (une longue chaîne de caractères)
5. **Gardez ce token secret !**

### 6. Configurer le fichier .env

1. Copiez le fichier d'exemple :
```bash
cp .env.example .env
```

2. Éditez le fichier `.env` et remplacez `votre_token_ici` par votre token :
```bash
nano .env
```

Contenu du fichier `.env` :
```
TELEGRAM_BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz
```

### 7. Créer le répertoire data

Ce répertoire stockera les alertes et les graphiques temporaires.

```bash
mkdir -p data
```

### 8. Lancer le bot

```bash
python bot.py
```

Vous devriez voir :
```
🤖 Bot démarré avec succès !
✅ En attente de commandes...
```

### 9. Tester le bot

1. Ouvrez Telegram
2. Recherchez votre bot par son username
3. Cliquez sur "Démarrer" ou envoyez `/start`
4. Le bot devrait répondre avec un message de bienvenue

## Dépannage

### Erreur : "TELEGRAM_BOT_TOKEN non trouvé"

Vérifiez que :
- Le fichier `.env` existe dans le répertoire du projet
- Le token est correctement copié sans espaces
- Le fichier `.env` n'est pas vide

### Erreur : "ModuleNotFoundError"

Assurez-vous que :
- L'environnement virtuel est activé (vous devez voir `(venv)`)
- Vous avez bien exécuté `pip install -r requirements.txt`

### Le bot ne répond pas

Vérifiez que :
- Le bot est bien lancé (vous devez voir les logs dans le terminal)
- Vous avez bien cliqué sur "Démarrer" dans Telegram
- Votre connexion Internet fonctionne

## Désactivation de l'environnement virtuel

Lorsque vous avez fini de travailler sur le projet :

```bash
deactivate
```

## Exécution en arrière-plan

Pour lancer le bot en arrière-plan (serveur) :

```bash
nohup python bot.py > bot.log 2>&1 &
```

Pour arrêter le bot :
```bash
pkill -f bot.py
```

## Mise à jour

Pour mettre à jour les dépendances :

```bash
source venv/bin/activate
pip install --upgrade -r requirements.txt
```
