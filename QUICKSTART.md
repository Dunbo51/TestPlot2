# Guide de démarrage rapide

## En 5 minutes

### 1. Obtenir un token Telegram

1. Ouvrez Telegram
2. Recherchez `@BotFather`
3. Envoyez `/newbot`
4. Suivez les instructions
5. Copiez le token fourni

### 2. Configurer le bot

```bash
cp .env.example .env
nano .env
```

Collez votre token :
```
TELEGRAM_BOT_TOKEN=votre_token_ici
```

### 3. Installer et lancer

```bash
chmod +x start.sh
./start.sh
```

Le script fait tout automatiquement :
- Crée l'environnement virtuel si nécessaire
- Installe les dépendances
- Lance le bot

### 4. Tester

1. Ouvrez Telegram
2. Recherchez votre bot
3. Envoyez `/start`

## Commandes de base

```
/price AAPL          # Prix d'Apple
/chart TSLA 1y       # Graphique Tesla sur 1 an
/alert MSFT above 400 # Alerte Microsoft > 400$
/listalerts          # Voir vos alertes
```

## Besoin d'aide ?

- Documentation complète : [README.md](README.md)
- Installation détaillée : [MDs/INSTALLATION.md](MDs/INSTALLATION.md)
- Guide d'utilisation : [MDs/UTILISATION.md](MDs/UTILISATION.md)
- FAQ : [MDs/FAQ.md](MDs/FAQ.md)

## Arrêter le bot

Appuyez sur `Ctrl+C` dans le terminal.

## Lancer en arrière-plan

```bash
nohup ./start.sh > bot.log 2>&1 &
```

Voir les logs :
```bash
tail -f bot.log
```

Arrêter :
```bash
pkill -f bot.py
```
