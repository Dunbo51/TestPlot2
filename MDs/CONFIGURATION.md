# Guide de Configuration

## Configuration du Bot Telegram

### Obtenir un token Telegram

1. **Ouvrez Telegram** et recherchez `@BotFather`
2. **Créez un nouveau bot** :
   ```
   /newbot
   ```
3. **Suivez les instructions** :
   - Nom du bot : "Mon Bot Actions" (ou autre)
   - Username : doit finir par "bot", ex: "monbot_actions_bot"
4. **Récupérez le token** fourni par BotFather
5. **Gardez ce token secret !**

### Configurer le fichier .env

Le fichier `.env` contient les variables d'environnement sensibles.

**Créer le fichier :**
```bash
cp .env.example .env
```

**Éditer le fichier :**
```bash
nano .env
```

**Contenu du fichier :**
```
TELEGRAM_BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz
```

Remplacez la valeur par votre véritable token.

---

## Configuration avancée

### Modifier l'intervalle de vérification des alertes

Par défaut, les alertes sont vérifiées **toutes les 5 minutes** (300 secondes).

**Dans `bot.py`, ligne ~457 :**
```python
job_queue.run_repeating(check_alerts, interval=300, first=10)
```

**Pour modifier l'intervalle :**
```python
# Vérifier toutes les 2 minutes
job_queue.run_repeating(check_alerts, interval=120, first=10)

# Vérifier toutes les 10 minutes
job_queue.run_repeating(check_alerts, interval=600, first=10)
```

**Note :** Un intervalle trop court peut causer des limitations d'API Yahoo Finance.

---

### Personnaliser les périodes de graphiques

Les périodes disponibles pour `/chart` sont définies dans la fonction `get_chart`.

**Dans `bot.py`, ligne ~206 :**
```python
valid_periods = ['1d', '5d', '1mo', '3mo', '6mo', '1y', '2y', '5y', '10y']
```

**Ajouter de nouvelles périodes :**
```python
valid_periods = ['1d', '5d', '1mo', '3mo', '6mo', '1y', '2y', '5y', '10y', 'ytd', 'max']
```

---

### Modifier le style des graphiques

Les graphiques sont générés avec matplotlib.

**Dans `bot.py`, ligne ~227-234 :**
```python
plt.figure(figsize=(12, 6))
plt.plot(hist.index, hist['Close'], linewidth=2, color='#2E86AB')
plt.fill_between(hist.index, hist['Close'], alpha=0.3, color='#2E86AB')
```

**Personnalisation des couleurs :**
```python
# Graphique vert
plt.plot(hist.index, hist['Close'], linewidth=2, color='#27AE60')
plt.fill_between(hist.index, hist['Close'], alpha=0.3, color='#27AE60')

# Graphique rouge
plt.plot(hist.index, hist['Close'], linewidth=2, color='#E74C3C')
plt.fill_between(hist.index, hist['Close'], alpha=0.3, color='#E74C3C')

# Sans remplissage
plt.plot(hist.index, hist['Close'], linewidth=2, color='#2E86AB')
```

**Changer la taille du graphique :**
```python
plt.figure(figsize=(16, 8))  # Plus grand
plt.figure(figsize=(10, 5))  # Plus petit
```

---

### Configurer le niveau de logging

Par défaut, le bot log les informations importantes.

**Dans `bot.py`, ligne ~28-32 :**
```python
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
```

**Niveaux de logging disponibles :**
```python
level=logging.DEBUG    # Tous les détails (développement)
level=logging.INFO     # Informations importantes (par défaut)
level=logging.WARNING  # Uniquement les avertissements
level=logging.ERROR    # Uniquement les erreurs
```

**Enregistrer les logs dans un fichier :**
```python
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO,
    handlers=[
        logging.FileHandler("bot.log"),
        logging.StreamHandler()
    ]
)
```

---

### Changer l'emplacement du fichier d'alertes

Par défaut, les alertes sont stockées dans `data/alerts.json`.

**Dans `bot.py`, ligne ~38 :**
```python
ALERTS_FILE = 'data/alerts.json'
```

**Modifier l'emplacement :**
```python
ALERTS_FILE = '/var/data/alerts.json'           # Chemin absolu
ALERTS_FILE = 'alertes/mes_alertes.json'        # Autre répertoire
```

---

## Configuration du serveur de production

### Exécution en arrière-plan avec systemd

Créez un fichier service pour systemd :

**Créer le fichier `/etc/systemd/system/telegram-bot.service` :**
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
RestartSec=10

[Install]
WantedBy=multi-user.target
```

**Activer et démarrer le service :**
```bash
sudo systemctl daemon-reload
sudo systemctl enable telegram-bot
sudo systemctl start telegram-bot
```

**Commandes utiles :**
```bash
sudo systemctl status telegram-bot   # Voir le statut
sudo systemctl stop telegram-bot     # Arrêter le bot
sudo systemctl restart telegram-bot  # Redémarrer le bot
sudo journalctl -u telegram-bot -f   # Voir les logs en temps réel
```

---

### Exécution avec screen

Alternative simple pour lancer le bot en arrière-plan :

```bash
screen -S telegram-bot
source venv/bin/activate
python bot.py
# Appuyez sur Ctrl+A puis D pour détacher
```

**Revenir à la session :**
```bash
screen -r telegram-bot
```

**Lister les sessions :**
```bash
screen -ls
```

---

### Exécution avec tmux

Autre alternative avec tmux :

```bash
tmux new -s telegram-bot
source venv/bin/activate
python bot.py
# Appuyez sur Ctrl+B puis D pour détacher
```

**Revenir à la session :**
```bash
tmux attach -t telegram-bot
```

---

## Variables d'environnement supplémentaires

### Ajouter une devise par défaut

**Dans `.env` :**
```
TELEGRAM_BOT_TOKEN=votre_token
DEFAULT_CURRENCY=EUR
DEFAULT_MARKET=PA
```

**Dans `bot.py` :**
```python
DEFAULT_CURRENCY = os.getenv('DEFAULT_CURRENCY', 'USD')
DEFAULT_MARKET = os.getenv('DEFAULT_MARKET', '')
```

### Limiter l'accès à certains utilisateurs

**Dans `.env` :**
```
TELEGRAM_BOT_TOKEN=votre_token
ALLOWED_USERS=123456789,987654321
```

**Dans `bot.py`, ajouter une vérification :**
```python
ALLOWED_USERS = os.getenv('ALLOWED_USERS', '').split(',')

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.effective_user.id)
    if ALLOWED_USERS and user_id not in ALLOWED_USERS:
        await update.message.reply_text("Désolé, vous n'êtes pas autorisé à utiliser ce bot.")
        return
    # ... reste du code
```

---

## Sécurité

### Protéger le fichier .env

```bash
chmod 600 .env
```

### Ne jamais commiter le .env dans git

Le fichier `.gitignore` contient déjà `.env`, mais vérifiez :

```bash
cat .gitignore | grep .env
```

### Régénérer le token en cas de fuite

Si votre token a été exposé :
1. Allez sur @BotFather
2. Utilisez `/mybots`
3. Sélectionnez votre bot
4. Cliquez sur "API Token"
5. Cliquez sur "Revoke current token"
6. Copiez le nouveau token dans `.env`

---

## Sauvegarde

### Sauvegarder les alertes

```bash
cp data/alerts.json data/alerts_backup_$(date +%Y%m%d).json
```

### Automatiser la sauvegarde (crontab)

```bash
crontab -e
```

Ajouter :
```
0 2 * * * cp /home/alexandre/TestPlotus/data/alerts.json /home/alexandre/backups/alerts_$(date +\%Y\%m\%d).json
```

---

## Optimisations

### Mise en cache des données

Pour réduire les appels à l'API Yahoo Finance, vous pouvez implémenter un cache simple :

```python
from functools import lru_cache
from datetime import datetime, timedelta

@lru_cache(maxsize=128)
def get_stock_price_cached(symbol: str, timestamp: int):
    ticker = yf.Ticker(symbol)
    return ticker.info

# Utiliser avec un timestamp arrondi à 5 minutes
timestamp = int(datetime.now().timestamp() / 300) * 300
info = get_stock_price_cached(symbol, timestamp)
```

---

## Dépannage de configuration

### Le bot ne démarre pas

1. Vérifiez que le token est correct dans `.env`
2. Vérifiez les permissions : `ls -la .env`
3. Vérifiez les logs : regardez les messages d'erreur

### Les alertes ne se déclenchent pas

1. Vérifiez que le bot est lancé
2. Vérifiez les logs pour voir si `check_alerts` s'exécute
3. Vérifiez que le fichier `data/alerts.json` existe

### Les graphiques ne s'affichent pas

1. Vérifiez que matplotlib est installé : `pip list | grep matplotlib`
2. Vérifiez que le répertoire `data/` existe
3. Vérifiez les permissions d'écriture : `ls -ld data/`
