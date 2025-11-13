# Bot Telegram - Suivi des Actions Boursières

Un bot Telegram complet pour suivre les cours des actions en temps réel, générer des graphiques et recevoir des alertes de prix.

## Fonctionnalités

- **Prix en temps réel** : Consultez le prix actuel de n'importe quelle action
- **Graphiques d'évolution** : Visualisez l'historique des prix sur différentes périodes
- **Alertes de prix** : Recevez des notifications quand une action atteint votre objectif
- **Multi-marchés** : Actions américaines, européennes, cryptomonnaies, etc.

## Aperçu rapide

```bash
# Installation
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Configuration
cp .env.example .env
# Éditez .env avec votre token Telegram

# Lancement
python bot.py
```

## Commandes disponibles

| Commande | Description | Exemple |
|----------|-------------|---------|
| `/start` | Message de bienvenue | `/start` |
| `/help` | Aide détaillée | `/help` |
| `/price` | Prix actuel d'une action | `/price AAPL` |
| `/chart` | Graphique d'évolution | `/chart TSLA 3mo` |
| `/alert` | Créer une alerte | `/alert MSFT above 400` |
| `/listalerts` | Voir vos alertes | `/listalerts` |
| `/removealert` | Supprimer une alerte | `/removealert 0` |

## Exemples d'utilisation

### Consulter le prix d'une action
```
/price AAPL
```
Réponse :
```
📈 Apple Inc.
━━━━━━━━━━━━━━━━━━━━
💰 Prix actuel : 182.50 USD
📊 Variation : +2.30 (+1.28%)
📌 Clôture précédente : 180.20 USD
```

### Générer un graphique
```
/chart TSLA 1y
```
Le bot génère un graphique montrant l'évolution du prix de Tesla sur 1 an.

### Créer une alerte
```
/alert AAPL above 180
```
Vous recevrez une notification Telegram quand Apple dépassera 180$.

## Prérequis

- Python 3.8 ou supérieur
- Un compte Telegram
- Token de bot Telegram (obtenu via @BotFather)
- Connexion Internet

## Installation complète

### 1. Créer l'environnement virtuel

```bash
python3 -m venv venv
source venv/bin/activate  # Linux/MacOS
# venv\Scripts\activate   # Windows
```

### 2. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 3. Obtenir un token Telegram

1. Ouvrez Telegram et recherchez **@BotFather**
2. Envoyez `/newbot` et suivez les instructions
3. Récupérez le token fourni

### 4. Configurer le bot

```bash
cp .env.example .env
nano .env
```

Ajoutez votre token :
```
TELEGRAM_BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz
```

### 5. Lancer le bot

```bash
python bot.py
```

Vous devriez voir :
```
🤖 Bot démarré avec succès !
✅ En attente de commandes...
```

## Documentation complète

La documentation détaillée est disponible dans le répertoire `MDs/` :

- **[INSTALLATION.md](MDs/INSTALLATION.md)** - Guide d'installation détaillé
- **[UTILISATION.md](MDs/UTILISATION.md)** - Guide complet d'utilisation
- **[CONFIGURATION.md](MDs/CONFIGURATION.md)** - Configuration avancée
- **[ARCHITECTURE.md](MDs/ARCHITECTURE.md)** - Architecture du code
- **[FAQ.md](MDs/FAQ.md)** - Questions fréquemment posées

## Structure du projet

```
TestPlotus/
├── bot.py                 # Code principal du bot
├── requirements.txt       # Dépendances Python
├── .env                   # Configuration (token)
├── .env.example          # Exemple de configuration
├── .gitignore            # Fichiers à ignorer
├── venv/                 # Environnement virtuel
├── data/                 # Données persistantes
│   └── alerts.json       # Alertes des utilisateurs
└── MDs/                  # Documentation
    ├── INSTALLATION.md
    ├── UTILISATION.md
    ├── CONFIGURATION.md
    ├── ARCHITECTURE.md
    └── FAQ.md
```

## Technologies utilisées

- **python-telegram-bot** (20.7) - Framework pour bots Telegram
- **yfinance** (0.2.36) - Données financières Yahoo Finance
- **matplotlib** (3.8.2) - Génération de graphiques
- **python-dotenv** (1.0.0) - Gestion des variables d'environnement
- **pandas** (2.1.4) - Manipulation de données

## Symboles d'actions

### Actions américaines
- Apple : `AAPL`
- Tesla : `TSLA`
- Microsoft : `MSFT`
- Google : `GOOGL`
- Amazon : `AMZN`

### Actions françaises
- LVMH : `MC.PA`
- L'Oréal : `OR.PA`
- TotalEnergies : `TTE.PA`
- Sanofi : `SAN.PA`

### Cryptomonnaies
- Bitcoin : `BTC-USD`
- Ethereum : `ETH-USD`

Pour trouver d'autres symboles : https://finance.yahoo.com/

## Fonctionnalités avancées

### Alertes automatiques

Les alertes sont vérifiées toutes les 5 minutes. Quand une condition est remplie, vous recevez une notification Telegram et l'alerte est automatiquement supprimée.

### Graphiques personnalisés

Les graphiques supportent plusieurs périodes :
- Court terme : `1d`, `5d`, `1mo`
- Moyen terme : `3mo`, `6mo`, `1y`
- Long terme : `2y`, `5y`, `10y`

### Multi-utilisateurs

Le bot peut gérer plusieurs utilisateurs simultanément. Chaque utilisateur a ses propres alertes.

## Déploiement en production

### Avec systemd (recommandé)

Créez `/etc/systemd/system/telegram-bot.service` :

```ini
[Unit]
Description=Bot Telegram Actions
After=network.target

[Service]
Type=simple
User=alexandre
WorkingDirectory=/home/alexandre/TestPlotus
Environment="PATH=/home/alexandre/TestPlotus/venv/bin"
ExecStart=/home/alexandre/TestPlotus/venv/bin/python bot.py
Restart=always

[Install]
WantedBy=multi-user.target
```

Puis :
```bash
sudo systemctl enable telegram-bot
sudo systemctl start telegram-bot
```

### En arrière-plan simple

```bash
nohup python bot.py > bot.log 2>&1 &
```

## Dépannage

### Le bot ne démarre pas

- Vérifiez que le token est correct dans `.env`
- Vérifiez que l'environnement virtuel est activé
- Vérifiez que toutes les dépendances sont installées : `pip list`

### Les alertes ne fonctionnent pas

- Vérifiez que le bot est en cours d'exécution
- Vérifiez les logs pour voir les erreurs
- Vérifiez que le fichier `data/alerts.json` existe

### "Action non trouvée"

- Vérifiez le symbole sur https://finance.yahoo.com/
- Pour les actions non-US, ajoutez le suffixe du marché (`.PA`, `.DE`, etc.)

Pour plus d'aide, consultez [FAQ.md](MDs/FAQ.md).

## Sécurité

- Le token Telegram est stocké dans `.env` (non versionné)
- Les permissions du fichier `.env` doivent être restrictives : `chmod 600 .env`
- Ne partagez jamais votre token publiquement
- Les alertes sont stockées localement et privées

## Performance

Le bot utilise :
- Asyncio pour la gestion asynchrone
- Job queue pour les tâches périodiques
- Cache possible pour optimiser les requêtes API

## Limitations

- Données Yahoo Finance avec délai de 15-20 minutes (marchés gratuits)
- Pas de limite stricte sur le nombre de requêtes, mais évitez le spam
- Les graphiques sont générés à la demande (peut prendre quelques secondes)

## Améliorations possibles

- [ ] Ajout d'indicateurs techniques (RSI, MACD, etc.)
- [ ] Support de plusieurs devises
- [ ] Comparaison de plusieurs actions
- [ ] Export des données en CSV
- [ ] Dashboard web avec Streamlit
- [ ] Notifications par email
- [ ] Support d'autres sources de données (Alpha Vantage, etc.)

## Contribution

Les contributions sont les bienvenues ! Pour contribuer :

1. Fork le projet
2. Créez une branche pour votre fonctionnalité
3. Committez vos changements
4. Poussez vers la branche
5. Ouvrez une Pull Request

## Licence

Ce projet est à usage éducatif et personnel. Vérifiez les conditions d'utilisation de Yahoo Finance pour un usage commercial.

## Support

- Documentation : Voir le répertoire `MDs/`
- FAQ : [FAQ.md](MDs/FAQ.md)
- Issues : Créez une issue sur GitHub (si applicable)

## Remerciements

- **python-telegram-bot** - Framework Telegram
- **yfinance** - Données financières
- **matplotlib** - Génération de graphiques
- **Yahoo Finance** - Source des données

---

Développé avec Python et Telegram Bot API

Pour toute question, consultez la [documentation complète](MDs/) ou la [FAQ](MDs/FAQ.md).
