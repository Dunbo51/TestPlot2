# Architecture du Bot

## Vue d'ensemble

Le bot Telegram est construit avec Python et utilise plusieurs bibliothèques clés pour fonctionner :

```
Bot Telegram
    ↓
python-telegram-bot (gestion des commandes)
    ↓
yfinance (données financières) + matplotlib (graphiques)
    ↓
Stockage JSON (alertes)
```

---

## Structure des fichiers

```
TestPlotus/
├── bot.py                 # Code principal du bot
├── requirements.txt       # Dépendances Python
├── .env                   # Variables d'environnement (TOKEN)
├── .env.example          # Exemple de configuration
├── .gitignore            # Fichiers à ignorer par git
├── venv/                 # Environnement virtuel Python
├── data/                 # Données persistantes
│   ├── alerts.json       # Alertes des utilisateurs
│   └── chart_*.png       # Graphiques temporaires
└── MDs/                  # Documentation
    ├── INSTALLATION.md
    ├── UTILISATION.md
    ├── CONFIGURATION.md
    ├── ARCHITECTURE.md
    └── FAQ.md
```

---

## Architecture du code

### 1. Importations et configuration

**Lignes 1-39 de `bot.py`**

```python
# Bibliothèques standard
import os, json, logging
from datetime import datetime, timedelta
from typing import Dict, List
import asyncio

# Bibliothèques Telegram
from telegram import Update
from telegram.ext import Application, CommandHandler, ...

# Bibliothèques de données
from dotenv import load_dotenv
import yfinance as yf
import matplotlib.pyplot as plt
```

**Configuration :**
- Logging pour tracer les événements
- Chargement du token depuis `.env`
- Configuration de matplotlib en mode non-interactif

---

### 2. Classe AlertManager

**Lignes 42-97 de `bot.py`**

Gestionnaire des alertes de prix des utilisateurs.

**Responsabilités :**
- Charger les alertes depuis `data/alerts.json`
- Sauvegarder les alertes dans le fichier JSON
- Ajouter/supprimer des alertes par utilisateur
- Récupérer les alertes d'un utilisateur ou toutes les alertes

**Structure de données :**
```json
{
  "123456789": [
    {
      "symbol": "AAPL",
      "target_price": 180.0,
      "condition": "above",
      "created_at": "2025-01-15T10:30:00"
    }
  ]
}
```

**Méthodes principales :**
- `_load_alerts()` : Charge les alertes depuis le fichier
- `_save_alerts()` : Sauvegarde les alertes dans le fichier
- `add_alert(user_id, symbol, target_price, condition)` : Ajoute une alerte
- `get_user_alerts(user_id)` : Récupère les alertes d'un utilisateur
- `remove_alert(user_id, index)` : Supprime une alerte
- `get_all_alerts()` : Récupère toutes les alertes

---

### 3. Handlers de commandes

Chaque commande Telegram a un handler asynchrone.

#### /start - Message de bienvenue
**Lignes 104-124**
- Affiche un message de bienvenue
- Liste toutes les commandes disponibles
- Fournit des exemples d'utilisation

#### /help - Aide détaillée
**Lignes 127-153**
- Documentation complète de chaque commande
- Exemples pratiques
- Liste des symboles d'actions courants

#### /price - Prix actuel
**Lignes 156-215**

**Flux :**
1. Validation du symbole fourni
2. Récupération des données via `yfinance`
3. Extraction du prix actuel, clôture précédente, etc.
4. Calcul de la variation (montant et pourcentage)
5. Formatage et envoi du message

**Données récupérées :**
- `currentPrice` ou `regularMarketPrice` : Prix actuel
- `previousClose` : Clôture précédente
- `currency` : Devise (USD, EUR, etc.)
- `longName` : Nom complet de l'entreprise

#### /chart - Graphique d'évolution
**Lignes 218-282**

**Flux :**
1. Validation du symbole et de la période
2. Récupération de l'historique via `yfinance`
3. Génération du graphique avec `matplotlib`
4. Sauvegarde temporaire du fichier PNG
5. Envoi du graphique à l'utilisateur
6. Suppression du fichier temporaire

**Périodes supportées :**
- Intraday : `1d`, `5d`
- Court terme : `1mo`, `3mo`, `6mo`
- Long terme : `1y`, `2y`, `5y`, `10y`

**Personnalisation du graphique :**
- Taille : 12x6 pouces
- Couleur : Bleu (#2E86AB)
- Remplissage avec transparence
- Grille pour faciliter la lecture
- Format de date adapté à la période

#### /alert - Créer une alerte
**Lignes 285-332**

**Flux :**
1. Validation des paramètres (symbole, condition, prix)
2. Vérification que l'action existe
3. Ajout de l'alerte via `AlertManager`
4. Confirmation à l'utilisateur

**Conditions :**
- `above` : Alerte quand prix >= target_price
- `below` : Alerte quand prix <= target_price

#### /listalerts - Lister les alertes
**Lignes 335-356**

**Flux :**
1. Récupération des alertes de l'utilisateur
2. Formatage de la liste avec index
3. Affichage ou message "Aucune alerte"

#### /removealert - Supprimer une alerte
**Lignes 359-381**

**Flux :**
1. Validation de l'index
2. Suppression via `AlertManager`
3. Confirmation de suppression

---

### 4. Système de vérification des alertes

**Fonction `check_alerts()` - Lignes 384-421**

**Exécution :**
- Lancée toutes les 5 minutes par le `job_queue`
- Vérification asynchrone en arrière-plan

**Flux :**
1. Récupérer toutes les alertes de tous les utilisateurs
2. Pour chaque alerte :
   - Récupérer le prix actuel de l'action
   - Vérifier si la condition est remplie
   - Si déclenchée : envoyer une notification et marquer pour suppression
3. Supprimer les alertes déclenchées

**Gestion des erreurs :**
- Les erreurs sont loggées mais ne bloquent pas les autres alertes
- Permet de continuer même si une action est indisponible

---

### 5. Fonction principale

**Fonction `main()` - Lignes 428-462**

**Initialisation :**
1. Vérification du token Telegram
2. Création de l'application Telegram
3. Enregistrement des handlers de commandes
4. Configuration du job_queue pour les alertes
5. Démarrage du polling (écoute des messages)

**Job Queue :**
```python
job_queue.run_repeating(check_alerts, interval=300, first=10)
```
- `interval=300` : Exécution toutes les 5 minutes (300 secondes)
- `first=10` : Première exécution après 10 secondes

---

## Flux de données

### Requête /price

```
Utilisateur → /price AAPL
    ↓
Handler get_price()
    ↓
yfinance.Ticker("AAPL")
    ↓
ticker.info
    ↓
Extraction des données (prix, variation, etc.)
    ↓
Formatage du message
    ↓
Envoi à l'utilisateur
```

### Requête /chart

```
Utilisateur → /chart AAPL 3mo
    ↓
Handler get_chart()
    ↓
yfinance.Ticker("AAPL").history(period="3mo")
    ↓
matplotlib.pyplot (génération graphique)
    ↓
Sauvegarde temporaire (data/chart_AAPL_123456789.png)
    ↓
Envoi de la photo
    ↓
Suppression du fichier temporaire
```

### Création d'alerte

```
Utilisateur → /alert AAPL above 180
    ↓
Handler create_alert()
    ↓
Vérification que AAPL existe (yfinance)
    ↓
AlertManager.add_alert()
    ↓
Sauvegarde dans data/alerts.json
    ↓
Confirmation à l'utilisateur
```

### Vérification des alertes (toutes les 5 min)

```
Job Queue → check_alerts()
    ↓
AlertManager.get_all_alerts()
    ↓
Pour chaque alerte :
    ↓
yfinance.Ticker(symbol).info
    ↓
Vérification condition (above/below)
    ↓
Si déclenchée :
    ↓
Notification Telegram
    ↓
Suppression de l'alerte
```

---

## Technologies utilisées

### python-telegram-bot

**Version :** 20.7

**Utilisation :**
- Gestion des commandes (`CommandHandler`)
- Envoi de messages (`reply_text`, `reply_photo`)
- Job queue pour les tâches périodiques
- Gestion des mises à jour (polling)

**Documentation :** https://python-telegram-bot.org/

---

### yfinance

**Version :** 0.2.36

**Utilisation :**
- Récupération des prix en temps réel
- Historique des prix
- Métadonnées des actions (nom, devise, etc.)

**Limitations :**
- Données en temps réel avec délai de 15-20 minutes (marchés gratuits)
- Pas de garantie de disponibilité (API non officielle)
- Limitation du nombre de requêtes (pas de quota strict mais éviter le spam)

**Documentation :** https://pypi.org/project/yfinance/

---

### matplotlib

**Version :** 3.8.2

**Utilisation :**
- Génération de graphiques de prix
- Personnalisation (couleurs, taille, grille)
- Export en PNG

**Backend :** `Agg` (non-interactif, adapté aux serveurs)

**Documentation :** https://matplotlib.org/

---

### python-dotenv

**Version :** 1.0.0

**Utilisation :**
- Chargement des variables d'environnement depuis `.env`
- Sécurisation du token Telegram

**Documentation :** https://pypi.org/project/python-dotenv/

---

## Patterns de conception utilisés

### Singleton Pattern (AlertManager)

Une seule instance d'`AlertManager` est créée et partagée :
```python
alert_manager = AlertManager(ALERTS_FILE)
```

### Async/Await Pattern

Toutes les fonctions de handlers sont asynchrones :
```python
async def get_price(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("...")
```

### Error Handling

Gestion des erreurs avec try/except :
```python
try:
    ticker = yf.Ticker(symbol)
    # ...
except Exception as e:
    logger.error(f"Erreur: {e}")
    await update.message.reply_text("❌ Erreur")
```

---

## Extensibilité

### Ajouter une nouvelle commande

1. **Créer le handler :**
```python
async def ma_commande(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Ma réponse")
```

2. **Enregistrer le handler :**
```python
application.add_handler(CommandHandler("macommande", ma_commande))
```

### Ajouter une nouvelle source de données

Exemple : ajouter CoinGecko pour les cryptos :

```python
from pycoingecko import CoinGeckoAPI

cg = CoinGeckoAPI()

async def crypto_price(update: Update, context: ContextTypes.DEFAULT_TYPE):
    symbol = context.args[0].lower()
    data = cg.get_price(ids=symbol, vs_currencies='usd')
    price = data[symbol]['usd']
    await update.message.reply_text(f"Prix : ${price}")
```

### Ajouter un système de notifications push

Utiliser le context pour envoyer des messages :
```python
async def send_notification(context, chat_id, message):
    await context.bot.send_message(chat_id=chat_id, text=message)
```

---

## Performance et optimisation

### Mise en cache

Pour réduire les appels API, implémenter un cache :
```python
from functools import lru_cache

@lru_cache(maxsize=100)
def get_ticker_cached(symbol, timestamp):
    return yf.Ticker(symbol)
```

### Parallélisation

Pour vérifier plusieurs alertes en parallèle :
```python
import asyncio

tasks = [check_single_alert(alert) for alert in alerts]
await asyncio.gather(*tasks)
```

---

## Sécurité

### Token Telegram

- Stocké dans `.env` (non versionné)
- Chargé avec `python-dotenv`
- Jamais exposé dans les logs

### Validation des entrées

- Vérification des symboles avant requête
- Validation des prix (float positif)
- Limitation des commandes aux utilisateurs autorisés (optionnel)

### Gestion des erreurs

- Try/except sur toutes les opérations réseau
- Logging des erreurs sans exposer de données sensibles
- Messages d'erreur génériques pour l'utilisateur

---

## Tests

### Tests manuels

1. Tester chaque commande individuellement
2. Tester avec des symboles invalides
3. Tester avec des périodes invalides
4. Tester la création et déclenchement d'alertes

### Tests automatisés (à implémenter)

```python
import unittest
from bot import AlertManager

class TestAlertManager(unittest.TestCase):
    def test_add_alert(self):
        manager = AlertManager('test_alerts.json')
        manager.add_alert(123, 'AAPL', 180, 'above')
        alerts = manager.get_user_alerts(123)
        self.assertEqual(len(alerts), 1)
```

---

## Maintenance

### Logs

- Tous les événements importants sont loggés
- Format : `timestamp - name - level - message`
- Niveau par défaut : INFO

### Mise à jour des dépendances

```bash
pip list --outdated
pip install --upgrade -r requirements.txt
```

### Monitoring

Surveiller :
- Disponibilité du bot (uptime)
- Erreurs dans les logs
- Nombre d'alertes actives
- Performance (temps de réponse)
