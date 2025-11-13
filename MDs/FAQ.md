# FAQ - Questions fréquemment posées

## Questions générales

### Qu'est-ce que ce bot ?

Un bot Telegram qui permet de :
- Consulter les prix des actions en temps réel
- Générer des graphiques d'évolution des prix
- Créer des alertes de prix avec notifications

### Est-ce gratuit ?

Oui, le bot utilise Yahoo Finance qui fournit des données gratuites. Il n'y a aucun coût pour l'utilisateur.

### Les données sont-elles en temps réel ?

Les données sont quasi temps-réel avec un léger délai (15-20 minutes pour les marchés gratuits). C'est suffisant pour un usage non-professionnel.

### Puis-je utiliser ce bot pour trader ?

Ce bot est conçu pour un usage informatif. Pour du trading actif, utilisez des plateformes professionnelles avec des données en temps réel certifiées.

---

## Installation et configuration

### Comment obtenir un token Telegram ?

1. Recherchez `@BotFather` sur Telegram
2. Envoyez `/newbot`
3. Suivez les instructions
4. Récupérez le token fourni

Voir le [guide d'installation](INSTALLATION.md) pour plus de détails.

### L'environnement virtuel est-il obligatoire ?

Non, mais c'est **fortement recommandé** pour :
- Isoler les dépendances
- Éviter les conflits avec d'autres projets
- Faciliter le déploiement

### Puis-je héberger le bot sur un serveur distant ?

Oui ! Vous pouvez l'héberger sur :
- Un VPS (AWS, DigitalOcean, etc.)
- Un Raspberry Pi
- Votre ordinateur personnel

Voir la section "Serveur de production" dans [CONFIGURATION.md](CONFIGURATION.md).

### Comment mettre à jour le bot ?

```bash
source venv/bin/activate
git pull  # Si vous utilisez git
pip install --upgrade -r requirements.txt
python bot.py
```

---

## Utilisation

### Quels symboles d'actions puis-je utiliser ?

Tous les symboles disponibles sur Yahoo Finance :
- **US** : AAPL, TSLA, MSFT, GOOGL, AMZN...
- **France** : MC.PA (LVMH), OR.PA (L'Oréal)...
- **Europe** : SAP.DE (SAP), ASML.AS (ASML)...

Pour trouver un symbole : https://finance.yahoo.com/

### Comment savoir le symbole d'une action française ?

Les actions françaises ont le suffixe `.PA` (pour Paris) :
- LVMH : `MC.PA`
- L'Oréal : `OR.PA`
- TotalEnergies : `TTE.PA`
- Sanofi : `SAN.PA`

### Puis-je suivre des cryptomonnaies ?

Oui, avec le suffixe `-USD` :
- Bitcoin : `BTC-USD`
- Ethereum : `ETH-USD`
- Dogecoin : `DOGE-USD`

Exemple : `/price BTC-USD`

### Combien d'alertes puis-je créer ?

Il n'y a pas de limite technique, mais soyez raisonnable pour ne pas surcharger le système. 10-20 alertes par utilisateur est une bonne pratique.

### Les alertes sont-elles déclenchées une seule fois ?

Oui, une alerte est automatiquement supprimée après déclenchement. Vous devez en créer une nouvelle si vous voulez être alerté à nouveau.

### À quelle fréquence les alertes sont-elles vérifiées ?

Toutes les **5 minutes** par défaut. Vous pouvez modifier cela dans la configuration (voir [CONFIGURATION.md](CONFIGURATION.md)).

### Puis-je créer une alerte avec une plage de prix ?

Non directement, mais vous pouvez créer deux alertes :
```
/alert AAPL above 180
/alert AAPL below 150
```

### Les graphiques peuvent-ils montrer plusieurs actions ?

Non, chaque graphique montre une seule action. Vous devez faire plusieurs requêtes :
```
/chart AAPL 1y
/chart TSLA 1y
/chart MSFT 1y
```

---

## Problèmes courants

### "Token non trouvé dans .env"

**Solution :**
1. Vérifiez que le fichier `.env` existe
2. Vérifiez qu'il contient `TELEGRAM_BOT_TOKEN=...`
3. Vérifiez qu'il n'y a pas d'espaces autour du `=`

```bash
cat .env
# Doit afficher : TELEGRAM_BOT_TOKEN=1234567890:ABC...
```

### "Action non trouvée"

**Causes possibles :**
- Le symbole est incorrect
- Vous avez oublié le suffixe (`.PA`, `.DE`, etc.)
- L'action n'existe pas sur Yahoo Finance

**Solution :**
Vérifiez sur https://finance.yahoo.com/

### "ModuleNotFoundError: No module named 'telegram'"

**Cause :** Les dépendances ne sont pas installées

**Solution :**
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### Le bot ne répond pas

**Causes possibles :**
1. Le bot n'est pas lancé
2. Le token est incorrect
3. Problème de connexion Internet

**Solution :**
1. Vérifiez que `python bot.py` est en cours d'exécution
2. Vérifiez les logs dans le terminal
3. Testez votre connexion Internet

### Les graphiques ne s'affichent pas

**Causes possibles :**
- matplotlib n'est pas installé
- Le répertoire `data/` n'existe pas
- Problème de permissions

**Solution :**
```bash
pip install matplotlib
mkdir -p data
chmod 755 data
```

### "RuntimeError: Cannot find reference"

**Cause :** Problème avec matplotlib en arrière-plan

**Solution :**
Vérifiez que matplotlib utilise le backend `Agg` :
```python
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
```

C'est déjà configuré dans `bot.py`.

### Les alertes ne se déclenchent pas

**Vérifications :**
1. Le bot est lancé ?
   ```bash
   ps aux | grep bot.py
   ```

2. Les alertes sont bien créées ?
   ```
   /listalerts
   ```

3. Le prix a bien atteint le seuil ?
   ```
   /price AAPL
   ```

4. Vérifiez les logs :
   ```bash
   tail -f bot.log
   ```

---

## Performance

### Le bot est lent à répondre

**Causes possibles :**
- Yahoo Finance est lent ou indisponible
- Trop de requêtes simultanées
- Connexion Internet lente

**Solutions :**
- Attendez quelques secondes
- Réessayez
- Implémentez un cache (voir [ARCHITECTURE.md](ARCHITECTURE.md))

### Puis-je améliorer les performances ?

Oui, plusieurs optimisations possibles :
1. **Cache** : Mettre en cache les réponses Yahoo Finance
2. **Async** : Le code utilise déjà asyncio
3. **Parallélisation** : Vérifier les alertes en parallèle

Voir [ARCHITECTURE.md](ARCHITECTURE.md) pour les détails.

---

## Sécurité

### Mon token est-il sécurisé ?

Oui, si vous suivez ces bonnes pratiques :
- Stocké dans `.env` (non versionné avec git)
- Permissions restrictives : `chmod 600 .env`
- Jamais exposé dans le code

### Que faire si mon token a fuité ?

1. Allez sur @BotFather
2. Envoyez `/mybots`
3. Sélectionnez votre bot
4. Cliquez sur "API Token"
5. Cliquez sur "Revoke current token"
6. Copiez le nouveau token dans `.env`

### Mes alertes sont-elles privées ?

Oui, les alertes sont stockées localement sur le serveur du bot et associées à votre ID Telegram unique. Personne d'autre ne peut les voir.

### Puis-je limiter l'accès au bot ?

Oui, voir la section "Limiter l'accès" dans [CONFIGURATION.md](CONFIGURATION.md).

---

## Données et sources

### D'où viennent les données ?

Yahoo Finance via la bibliothèque `yfinance`.

### Yahoo Finance peut-il bloquer l'accès ?

C'est rare, mais possible si vous faites trop de requêtes. Utilisez un cache pour réduire les appels.

### Les données sont-elles fiables ?

Yahoo Finance est une source réputée, mais pour du trading professionnel, utilisez des sources certifiées.

### Puis-je utiliser une autre source de données ?

Oui ! Vous pouvez remplacer `yfinance` par :
- **Alpha Vantage** (API gratuite avec limite)
- **Polygon.io** (payant, données pro)
- **IEX Cloud** (freemium)

Voir [ARCHITECTURE.md](ARCHITECTURE.md) pour l'implémentation.

---

## Fonctionnalités avancées

### Puis-je ajouter des indicateurs techniques ?

Oui, avec `pandas-ta` ou `TA-Lib` :
```python
import pandas_ta as ta

# RSI
rsi = ta.rsi(hist['Close'], length=14)

# Moyennes mobiles
sma = ta.sma(hist['Close'], length=20)
```

### Puis-je envoyer des alertes par email ?

Oui, avec `smtplib` :
```python
import smtplib

def send_email(subject, body):
    # Configuration SMTP
    # ...
```

### Puis-je créer un dashboard web ?

Oui, avec Flask ou Streamlit :
```python
import streamlit as st

st.title("Dashboard Actions")
symbol = st.text_input("Symbole")
if symbol:
    ticker = yf.Ticker(symbol)
    st.write(ticker.info)
```

### Puis-je créer des alertes conditionnelles complexes ?

Oui, modifiez la fonction `check_alerts()` :
```python
# Exemple : alerte si variation > 5%
if abs(change_percent) > 5:
    send_alert()
```

---

## Déploiement

### Quel serveur recommandez-vous ?

Pour un usage personnel :
- **Raspberry Pi** : Économique, toujours allumé
- **VPS** : DigitalOcean, Linode (5$/mois)
- **Cloud gratuit** : Oracle Cloud (tier gratuit), AWS (12 mois gratuits)

### Combien de ressources nécessaires ?

Très peu :
- **RAM** : 256 Mo suffisent
- **CPU** : 1 vCore suffit
- **Disque** : 1 Go largement suffisant

### Le bot peut-il gérer plusieurs utilisateurs ?

Oui, le bot est multi-utilisateur par défaut. Chaque utilisateur a ses propres alertes.

### Comment sauvegarder les données ?

```bash
# Sauvegarde manuelle
cp data/alerts.json ~/backups/

# Sauvegarde automatique (cron)
0 2 * * * cp /path/to/data/alerts.json /path/to/backups/alerts_$(date +\%Y\%m\%d).json
```

---

## Développement

### Puis-je contribuer au projet ?

Oui ! Le code est ouvert. Vous pouvez :
- Signaler des bugs
- Proposer des fonctionnalités
- Soumettre des pull requests

### Comment déboguer le bot ?

1. **Activer le mode DEBUG :**
```python
logging.basicConfig(level=logging.DEBUG)
```

2. **Ajouter des logs :**
```python
logger.debug(f"Valeur : {variable}")
```

3. **Tester les commandes manuellement :**
```python
if __name__ == '__main__':
    # Test
    symbol = "AAPL"
    ticker = yf.Ticker(symbol)
    print(ticker.info)
```

### Comment ajouter de nouveaux tests ?

```python
import unittest

class TestBot(unittest.TestCase):
    def test_price(self):
        # Test de la commande /price
        pass

if __name__ == '__main__':
    unittest.main()
```

---

## Support et communauté

### Où trouver de l'aide ?

1. Lisez la documentation dans `MDs/`
2. Consultez les logs : `tail -f bot.log`
3. Cherchez sur Google / Stack Overflow
4. Demandez sur les forums Python / Telegram

### Où signaler un bug ?

Si vous avez un dépôt GitHub :
1. Allez sur la page Issues
2. Cliquez sur "New Issue"
3. Décrivez le problème avec :
   - Version de Python
   - Message d'erreur complet
   - Étapes pour reproduire

### Comment proposer une nouvelle fonctionnalité ?

Créez une Issue avec :
- Description de la fonctionnalité
- Cas d'usage
- Exemple d'utilisation

---

## Légal

### Puis-je utiliser ce bot commercialement ?

Vérifiez les conditions d'utilisation de :
- Yahoo Finance (données)
- Telegram (plateforme)

Pour un usage commercial intensif, utilisez des API payantes certifiées.

### Dois-je mentionner Yahoo Finance ?

C'est une bonne pratique d'indiquer la source des données dans le bot :
```python
await update.message.reply_text(
    f"Prix : {price}\n\nSource : Yahoo Finance"
)
```

---

## Autres questions ?

Si votre question n'est pas listée ici :
1. Consultez [INSTALLATION.md](INSTALLATION.md)
2. Consultez [UTILISATION.md](UTILISATION.md)
3. Consultez [CONFIGURATION.md](CONFIGURATION.md)
4. Consultez [ARCHITECTURE.md](ARCHITECTURE.md)
