#!/usr/bin/env python3
"""
Bot Telegram pour interroger les valeurs des actions
Utilise Yahoo Finance pour récupérer les données financières
"""

import os
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List
import asyncio
import time
import pandas as pd

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)
from dotenv import load_dotenv
import yfinance as yf
import requests
import matplotlib
matplotlib.use('Agg')  # Backend non-interactif pour les serveurs
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

# Configuration du logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.DEBUG
)
logger = logging.getLogger(__name__)

# Activer le mode verbose pour les modules importants
logging.getLogger('telegram').setLevel(logging.DEBUG)
logging.getLogger('httpx').setLevel(logging.WARNING)  # Réduire le bruit de httpx

# Charger les variables d'environnement
load_dotenv()
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
ALPHAVANTAGE_API_KEY = os.getenv('ALPHAVANTAGE_API_KEY', 'demo')

# Fichier pour stocker les alertes
ALERTS_FILE = 'data/alerts.json'

# Cache pour les prix (éviter le rate limiting)
price_cache = {}
CACHE_DURATION = 300  # 5 minutes au lieu de 60 secondes
last_request_time = 0
MIN_REQUEST_INTERVAL = 3  # 3 secondes minimum entre chaque requête


class AlertManager:
    """Gestionnaire des alertes de prix"""

    def __init__(self, filepath: str):
        self.filepath = filepath
        self.alerts: Dict = self._load_alerts()

    def _load_alerts(self) -> Dict:
        """Charge les alertes depuis le fichier JSON"""
        if os.path.exists(self.filepath):
            try:
                with open(self.filepath, 'r') as f:
                    return json.load(f)
            except json.JSONDecodeError:
                return {}
        return {}

    def _save_alerts(self):
        """Sauvegarde les alertes dans le fichier JSON"""
        os.makedirs(os.path.dirname(self.filepath), exist_ok=True)
        with open(self.filepath, 'w') as f:
            json.dump(self.alerts, f, indent=2)

    def add_alert(self, user_id: int, symbol: str, target_price: float, condition: str):
        """Ajoute une alerte pour un utilisateur"""
        user_id_str = str(user_id)
        if user_id_str not in self.alerts:
            self.alerts[user_id_str] = []

        alert = {
            'symbol': symbol.upper(),
            'target_price': target_price,
            'condition': condition,  # 'above' ou 'below'
            'created_at': datetime.now().isoformat()
        }
        self.alerts[user_id_str].append(alert)
        self._save_alerts()

    def get_user_alerts(self, user_id: int) -> List[Dict]:
        """Récupère toutes les alertes d'un utilisateur"""
        return self.alerts.get(str(user_id), [])

    def remove_alert(self, user_id: int, index: int) -> bool:
        """Supprime une alerte par son index"""
        user_id_str = str(user_id)
        if user_id_str in self.alerts and 0 <= index < len(self.alerts[user_id_str]):
            self.alerts[user_id_str].pop(index)
            self._save_alerts()
            return True
        return False

    def get_all_alerts(self) -> Dict:
        """Récupère toutes les alertes"""
        return self.alerts


# Instance globale du gestionnaire d'alertes
alert_manager = AlertManager(ALERTS_FILE)


def get_stock_price_alphavantage(symbol: str):
    """Récupère le prix d'une action via Alpha Vantage (alternative à Yahoo)"""
    try:
        url = f'https://www.alphavantage.co/query'
        params = {
            'function': 'GLOBAL_QUOTE',
            'symbol': symbol,
            'apikey': ALPHAVANTAGE_API_KEY
        }

        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

        if 'Global Quote' not in data or not data['Global Quote']:
            logger.warning(f"Alpha Vantage: Aucune donnée pour {symbol}")
            return None

        quote = data['Global Quote']
        current_price = float(quote.get('05. price', 0))
        previous_close = float(quote.get('08. previous close', 0))

        if current_price == 0:
            return None

        return {
            'current_price': current_price,
            'previous_close': previous_close,
            'currency': 'USD',  # Alpha Vantage retourne principalement en USD
            'company_name': symbol,
            'timestamp': datetime.now(),
            'source': 'Alpha Vantage'
        }

    except Exception as e:
        logger.error(f"Erreur Alpha Vantage pour {symbol}: {e}")
        return None


def get_historical_data_alphavantage(symbol: str, period: str):
    """Récupère les données historiques via Alpha Vantage"""
    try:
        url = 'https://www.alphavantage.co/query'
        params = {
            'function': 'TIME_SERIES_DAILY',
            'symbol': symbol,
            'outputsize': 'full' if period in ['1y', '2y', '5y', '10y'] else 'compact',
            'apikey': ALPHAVANTAGE_API_KEY
        }

        logger.info(f"Récupération données historiques Alpha Vantage pour {symbol}")
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()
        data = response.json()

        if 'Time Series (Daily)' not in data:
            logger.warning(f"Alpha Vantage: Aucune donnée historique pour {symbol}")
            return None

        # Convertir en DataFrame pandas comme yfinance
        time_series = data['Time Series (Daily)']
        df_data = []

        for date_str, values in time_series.items():
            df_data.append({
                'Date': pd.to_datetime(date_str),
                'Close': float(values['4. close']),
                'Open': float(values['1. open']),
                'High': float(values['2. high']),
                'Low': float(values['3. low']),
                'Volume': int(values['5. volume'])
            })

        df = pd.DataFrame(df_data)
        df.set_index('Date', inplace=True)
        df.sort_index(inplace=True)

        # Filtrer selon la période demandée
        now = datetime.now()
        if period == '5d':
            start_date = now - timedelta(days=5)
        elif period == '1mo':
            start_date = now - timedelta(days=30)
        elif period == '3mo':
            start_date = now - timedelta(days=90)
        elif period == '6mo':
            start_date = now - timedelta(days=180)
        elif period == '1y':
            start_date = now - timedelta(days=365)
        elif period == '2y':
            start_date = now - timedelta(days=730)
        elif period == '5y':
            start_date = now - timedelta(days=1825)
        elif period == '10y':
            start_date = now - timedelta(days=3650)
        else:
            start_date = now - timedelta(days=30)

        df = df[df.index >= pd.to_datetime(start_date)]
        logger.info(f"Données Alpha Vantage: {len(df)} lignes après filtrage")

        return df

    except Exception as e:
        logger.error(f"Erreur récupération historique Alpha Vantage pour {symbol}: {e}")
        return None


def get_stock_price(symbol: str):
    """Récupère le prix d'une action avec cache pour éviter le rate limiting"""
    global last_request_time
    current_time = time.time()

    # Vérifier si on a une version en cache
    if symbol in price_cache:
        cached_data, cache_time = price_cache[symbol]
        if current_time - cache_time < CACHE_DURATION:
            logger.info(f"Prix de {symbol} récupéré du cache")
            return cached_data

    # Attendre si la dernière requête est trop récente
    time_since_last = current_time - last_request_time
    if time_since_last < MIN_REQUEST_INTERVAL:
        sleep_time = MIN_REQUEST_INTERVAL - time_since_last
        logger.info(f"Attente de {sleep_time:.1f}s pour éviter le rate limiting")
        time.sleep(sleep_time)

    last_request_time = time.time()

    # Essayer d'abord Yahoo Finance
    try:
        logger.info(f"Tentative de récupération via Yahoo Finance pour {symbol}")
        ticker = yf.Ticker(symbol)
        # Utiliser l'historique au lieu de info (moins restrictif)
        hist = ticker.history(period="5d")

        if not hist.empty:
            # Récupérer le dernier prix et le prix de clôture précédent
            current_price = hist['Close'].iloc[-1]
            previous_close = hist['Close'].iloc[-2] if len(hist) > 1 else current_price

            # Essayer de récupérer les infos supplémentaires
            info = {}
            try:
                info = ticker.info
            except Exception as e:
                logger.warning(f"Impossible de récupérer les infos complètes pour {symbol}: {e}")

            data = {
                'current_price': float(current_price),
                'previous_close': float(previous_close),
                'currency': info.get('currency', 'USD'),
                'company_name': info.get('longName', symbol),
                'timestamp': datetime.now(),
                'source': 'Yahoo Finance'
            }

            # Mettre en cache
            price_cache[symbol] = (data, current_time)
            logger.info(f"Prix de {symbol} récupéré via Yahoo Finance et mis en cache")

            return data

    except Exception as e:
        logger.warning(f"Yahoo Finance a échoué pour {symbol}: {e}")

    # Si Yahoo échoue, essayer Alpha Vantage
    logger.info(f"Tentative de récupération via Alpha Vantage pour {symbol}")
    data = get_stock_price_alphavantage(symbol)

    if data:
        # Mettre en cache
        price_cache[symbol] = (data, current_time)
        logger.info(f"Prix de {symbol} récupéré via Alpha Vantage et mis en cache")
        return data

    logger.error(f"Impossible de récupérer le prix de {symbol} via aucune source")
    return None


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Commande /start - Message de bienvenue"""
    logger.info(f"Commande /start reçue de l'utilisateur {update.effective_user.id}")
    welcome_message = """
🤖 Bienvenue sur le Bot Actions !

Je peux vous aider à suivre les cours des actions en temps réel.

Commandes disponibles :
/help - Afficher l'aide
/price <SYMBOLE> - Prix actuel d'une action
/chart <SYMBOLE> [période] - Graphique de l'évolution
/alert <SYMBOLE> <above|below> <PRIX> - Créer une alerte
/listalerts - Voir vos alertes
/removealert <INDEX> - Supprimer une alerte

Exemple : /price AAPL
Exemple : /chart TSLA 1mo
Exemple : /alert MSFT above 400
"""
    await update.message.reply_text(welcome_message)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Commande /help - Afficher l'aide détaillée"""
    help_text = """
📚 Aide - Bot Actions

🔹 /price <SYMBOLE>
Obtenir le prix actuel d'une action
Exemples : /price AAPL, /price GOOGL, /price MC.PA

🔹 /chart <SYMBOLE> [période]
Générer un graphique de l'évolution du prix
Périodes disponibles : 1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y
Exemple : /chart TSLA 3mo

🔹 /alert <SYMBOLE> <above|below> <PRIX>
Créer une alerte de prix
- above : alerte quand le prix dépasse le seuil
- below : alerte quand le prix passe sous le seuil
Exemple : /alert AAPL above 180

🔹 /listalerts
Afficher toutes vos alertes actives

🔹 /removealert <INDEX>
Supprimer une alerte par son numéro
Exemple : /removealert 0

💡 Symboles d'actions :
- Actions US : AAPL, TSLA, MSFT, GOOGL, AMZN...
- Actions FR : MC.PA (LVMH), OR.PA (L'Oréal)...
- Actions EU : utilisez le suffixe du marché
"""
    await update.message.reply_text(help_text)


async def get_price(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Commande /price - Obtenir le prix actuel d'une action"""
    logger.info(f"=== DEBUT get_price ===")
    logger.info(f"Commande /price reçue de l'utilisateur {update.effective_user.id}")

    try:
        if not context.args or len(context.args) < 1:
            logger.info("Pas d'argument fourni")
            await update.message.reply_text(
                "❌ Usage: /price <SYMBOLE>\nExemple : /price AAPL"
            )
            return

        symbol = context.args[0].upper()
        logger.info(f"Symbole demandé: {symbol}")

        await update.message.reply_text(f"🔍 Recherche du prix de {symbol}...")
        logger.info("Message de recherche envoyé")

        # Récupérer les données avec cache
        logger.info("Appel de get_stock_price")
        data = get_stock_price(symbol)
        logger.info(f"Données reçues: {data}")

        if data is None:
            logger.info("Aucune donnée trouvée")
            await update.message.reply_text(
                f"❌ Action '{symbol}' non trouvée.\n"
                "Vérifiez le symbole (ex: AAPL, TSLA, MC.PA)"
            )
            return

        # Extraire les informations
        current_price = data['current_price']
        previous_close = data['previous_close']
        currency = data['currency']
        company_name = data['company_name']
        logger.info(f"Prix extrait: {current_price} {currency}")

        # Calculer la variation
        if previous_close > 0:
            change = current_price - previous_close
            change_percent = (change / previous_close) * 100
            change_emoji = "📈" if change >= 0 else "📉"
            change_sign = "+" if change >= 0 else ""
        else:
            change_emoji = "💹"
            change_sign = ""
            change = 0
            change_percent = 0

        # Formater le message
        source_info = f"\n📡 Source : {data.get('source', 'Yahoo Finance')}" if 'source' in data else ""
        message = f"""
{change_emoji} {company_name}
━━━━━━━━━━━━━━━━━━━━
💰 Prix actuel : {current_price:.2f} {currency}
📊 Variation : {change_sign}{change:.2f} ({change_sign}{change_percent:.2f}%)
📌 Clôture précédente : {previous_close:.2f} {currency}

🕐 Dernière mise à jour : {data['timestamp'].strftime('%H:%M:%S')}{source_info}
"""
        logger.info("Message formaté, envoi en cours...")
        await update.message.reply_text(message)
        logger.info("Message envoyé avec succès")

    except Exception as e:
        logger.error(f"ERREUR dans get_price: {e}", exc_info=True)
        await update.message.reply_text(f"❌ Erreur: {e}")


async def get_chart(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Commande /chart - Générer un graphique de l'évolution du prix"""
    logger.info(f"=== DEBUT get_chart ===")

    try:
        if not context.args or len(context.args) < 1:
            await update.message.reply_text(
                "❌ Usage: /chart <SYMBOLE> [période]\n"
                "Périodes : 1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y\n"
                "Exemple : /chart AAPL 3mo"
            )
            return

        symbol = context.args[0].upper()
        period = context.args[1] if len(context.args) > 1 else '1mo'
        logger.info(f"Symbole: {symbol}, Période: {period}")

        # Valider la période
        valid_periods = ['1d', '5d', '1mo', '3mo', '6mo', '1y', '2y', '5y', '10y']
        if period not in valid_periods:
            await update.message.reply_text(
                f"❌ Période invalide. Utilisez : {', '.join(valid_periods)}"
            )
            return

        await update.message.reply_text(f"📊 Génération du graphique pour {symbol}...")

        # Essayer d'abord Yahoo Finance
        logger.info(f"Tentative Yahoo Finance pour données historiques de {symbol}")
        hist = None
        source = "Yahoo Finance"

        try:
            ticker = yf.Ticker(symbol)
            hist = ticker.history(period=period)
            logger.info(f"Yahoo Finance: {len(hist)} lignes reçues")

            if hist.empty:
                logger.warning("Yahoo Finance a retourné des données vides")
                hist = None
        except Exception as e:
            logger.warning(f"Yahoo Finance a échoué: {e}")
            hist = None

        # Si Yahoo échoue, essayer Alpha Vantage
        if hist is None or hist.empty:
            logger.info(f"Tentative Alpha Vantage pour données historiques de {symbol}")
            hist = get_historical_data_alphavantage(symbol, period)
            source = "Alpha Vantage"

            if hist is not None:
                logger.info(f"Alpha Vantage: {len(hist)} lignes reçues")

        # Si toujours vide, afficher erreur
        if hist is None or hist.empty:
            logger.error(f"Aucune source n'a retourné de données pour {symbol}")
            await update.message.reply_text(
                f"❌ Aucune donnée disponible pour {symbol}.\n"
                "Vérifiez le symbole ou réessayez plus tard."
            )
            return

        # Créer le graphique
        logger.info("Création du graphique matplotlib")
        plt.figure(figsize=(12, 6))
        plt.plot(hist.index, hist['Close'], linewidth=2, color='#2E86AB')
        plt.fill_between(hist.index, hist['Close'], alpha=0.3, color='#2E86AB')

        # Personnaliser le graphique
        plt.title(f'{symbol} - Évolution du prix ({period})', fontsize=16, fontweight='bold')
        plt.xlabel('Date', fontsize=12)
        plt.ylabel('Prix (USD)', fontsize=12)
        plt.grid(True, alpha=0.3)

        # Formater l'axe des dates
        ax = plt.gca()
        if period in ['1d', '5d']:
            ax.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M'))
        else:
            ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))
        plt.xticks(rotation=45)

        plt.tight_layout()

        # Sauvegarder le graphique
        chart_filename = f'data/chart_{symbol}_{update.effective_user.id}.png'
        logger.info(f"Sauvegarde du graphique dans {chart_filename}")
        plt.savefig(chart_filename, dpi=150, bbox_inches='tight')
        plt.close()

        # Envoyer le graphique
        logger.info("Envoi du graphique à Telegram")
        with open(chart_filename, 'rb') as chart_file:
            await update.message.reply_photo(
                photo=chart_file,
                caption=f"📊 {symbol} - Période: {period}\n📡 Source: {source}"
            )

        # Nettoyer le fichier temporaire
        logger.info("Suppression du fichier temporaire")
        os.remove(chart_filename)
        logger.info("Graphique envoyé avec succès")

    except Exception as e:
        logger.error(f"ERREUR dans get_chart: {e}", exc_info=True)
        await update.message.reply_text(
            f"❌ Erreur lors de la génération du graphique pour {symbol}.\n"
            "Vérifiez le symbole et réessayez."
        )


async def create_alert(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Commande /alert - Créer une alerte de prix"""
    if not context.args or len(context.args) < 3:
        await update.message.reply_text(
            "❌ Usage: /alert <SYMBOLE> <above|below> <PRIX>\n"
            "Exemple : /alert AAPL above 180"
        )
        return

    symbol = context.args[0].upper()
    condition = context.args[1].lower()

    if condition not in ['above', 'below']:
        await update.message.reply_text(
            "❌ Condition invalide. Utilisez 'above' ou 'below'."
        )
        return

    try:
        target_price = float(context.args[2])
    except ValueError:
        await update.message.reply_text("❌ Prix invalide. Utilisez un nombre.")
        return

    # Vérifier que l'action existe
    data = get_stock_price(symbol)
    if data is None:
        await update.message.reply_text(
            f"❌ Action '{symbol}' non trouvée."
        )
        return

    # Ajouter l'alerte
    user_id = update.effective_user.id
    alert_manager.add_alert(user_id, symbol, target_price, condition)

    condition_text = "au-dessus de" if condition == "above" else "en dessous de"
    await update.message.reply_text(
        f"✅ Alerte créée !\n"
        f"📌 {symbol} {condition_text} {target_price}\n\n"
        "Vous serez notifié lorsque le prix atteindra votre objectif."
    )


async def list_alerts(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Commande /listalerts - Afficher les alertes de l'utilisateur"""
    user_id = update.effective_user.id
    alerts = alert_manager.get_user_alerts(user_id)

    if not alerts:
        await update.message.reply_text(
            "📭 Vous n'avez aucune alerte active.\n"
            "Créez-en une avec /alert"
        )
        return

    message = "🔔 Vos alertes actives :\n━━━━━━━━━━━━━━━━━━━━\n\n"
    for i, alert in enumerate(alerts):
        condition_text = "au-dessus de" if alert['condition'] == "above" else "en dessous de"
        message += f"{i}. {alert['symbol']} {condition_text} {alert['target_price']}\n"

    message += f"\n💡 Utilisez /removealert <index> pour supprimer une alerte"

    await update.message.reply_text(message)


async def remove_alert(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Commande /removealert - Supprimer une alerte"""
    if not context.args or len(context.args) < 1:
        await update.message.reply_text(
            "❌ Usage: /removealert <INDEX>\n"
            "Exemple : /removealert 0\n\n"
            "Utilisez /listalerts pour voir vos alertes"
        )
        return

    try:
        index = int(context.args[0])
    except ValueError:
        await update.message.reply_text("❌ Index invalide. Utilisez un nombre.")
        return

    user_id = update.effective_user.id
    if alert_manager.remove_alert(user_id, index):
        await update.message.reply_text("✅ Alerte supprimée avec succès !")
    else:
        await update.message.reply_text(
            "❌ Alerte non trouvée. Vérifiez l'index avec /listalerts"
        )


async def check_alerts(context: ContextTypes.DEFAULT_TYPE):
    """Vérifier les alertes de prix périodiquement"""
    all_alerts = alert_manager.get_all_alerts()

    for user_id_str, user_alerts in all_alerts.items():
        user_id = int(user_id_str)
        alerts_to_remove = []

        for i, alert in enumerate(user_alerts):
            try:
                # Utiliser la fonction avec cache
                data = get_stock_price(alert['symbol'])
                if data is None:
                    logger.warning(f"Impossible de récupérer le prix de {alert['symbol']}")
                    continue

                current_price = data['current_price']

                triggered = False
                if alert['condition'] == 'above' and current_price >= alert['target_price']:
                    triggered = True
                elif alert['condition'] == 'below' and current_price <= alert['target_price']:
                    triggered = True

                if triggered:
                    condition_text = "a dépassé" if alert['condition'] == "above" else "est passé sous"
                    message = (
                        f"🔔 ALERTE DÉCLENCHÉE !\n\n"
                        f"📌 {alert['symbol']} {condition_text} {alert['target_price']}\n"
                        f"💰 Prix actuel : {current_price:.2f}\n"
                    )
                    await context.bot.send_message(chat_id=user_id, text=message)
                    alerts_to_remove.append(i)

                # Petit délai entre chaque vérification pour éviter le rate limiting
                await asyncio.sleep(1)

            except Exception as e:
                logger.error(f"Erreur lors de la vérification de l'alerte {alert}: {e}")

        # Supprimer les alertes déclenchées
        for index in reversed(alerts_to_remove):
            alert_manager.remove_alert(user_id, index)


async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Gestionnaire d'erreurs global"""
    logger.error(f"Exception while handling an update: {context.error}")


def main():
    """Fonction principale pour démarrer le bot"""
    if not TELEGRAM_BOT_TOKEN:
        logger.error("TELEGRAM_BOT_TOKEN non trouvé dans .env")
        print("❌ Erreur : Token Telegram non configuré.")
        print("📝 Créez un fichier .env avec votre token (voir .env.example)")
        return

    # Créer l'application
    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

    # Ajouter les handlers de commandes
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("price", get_price))
    application.add_handler(CommandHandler("chart", get_chart))
    application.add_handler(CommandHandler("alert", create_alert))
    application.add_handler(CommandHandler("listalerts", list_alerts))
    application.add_handler(CommandHandler("removealert", remove_alert))

    # Ajouter le gestionnaire d'erreurs
    application.add_error_handler(error_handler)

    # Ajouter le job pour vérifier les alertes toutes les 5 minutes
    job_queue = application.job_queue
    job_queue.run_repeating(check_alerts, interval=300, first=10)

    # Démarrer le bot
    logger.info("🤖 Bot démarré et prêt à recevoir des commandes")
    print("🤖 Bot démarré avec succès !")
    print("✅ En attente de commandes...")

    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == '__main__':
    main()
