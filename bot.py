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
import matplotlib
matplotlib.use('Agg')  # Backend non-interactif pour les serveurs
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

# Configuration du logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Charger les variables d'environnement
load_dotenv()
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')

# Fichier pour stocker les alertes
ALERTS_FILE = 'data/alerts.json'

# Cache pour les prix (éviter le rate limiting)
price_cache = {}
CACHE_DURATION = 60  # secondes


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


def get_stock_price(symbol: str):
    """Récupère le prix d'une action avec cache pour éviter le rate limiting"""
    current_time = time.time()

    # Vérifier si on a une version en cache
    if symbol in price_cache:
        cached_data, cache_time = price_cache[symbol]
        if current_time - cache_time < CACHE_DURATION:
            logger.info(f"Prix de {symbol} récupéré du cache")
            return cached_data

    # Récupérer les nouvelles données
    try:
        ticker = yf.Ticker(symbol)
        # Utiliser l'historique au lieu de info (moins restrictif)
        hist = ticker.history(period="5d")

        if hist.empty:
            return None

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
            'timestamp': datetime.now()
        }

        # Mettre en cache
        price_cache[symbol] = (data, current_time)
        logger.info(f"Prix de {symbol} mis en cache")

        return data

    except Exception as e:
        logger.error(f"Erreur lors de la récupération du prix de {symbol}: {e}")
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
    logger.info(f"Commande /price reçue de l'utilisateur {update.effective_user.id}")
    if not context.args or len(context.args) < 1:
        await update.message.reply_text(
            "❌ Usage: /price <SYMBOLE>\nExemple : /price AAPL"
        )
        return

    symbol = context.args[0].upper()
    await update.message.reply_text(f"🔍 Recherche du prix de {symbol}...")

    # Récupérer les données avec cache
    data = get_stock_price(symbol)

    if data is None:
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
    message = f"""
{change_emoji} {company_name}
━━━━━━━━━━━━━━━━━━━━
💰 Prix actuel : {current_price:.2f} {currency}
📊 Variation : {change_sign}{change:.2f} ({change_sign}{change_percent:.2f}%)
📌 Clôture précédente : {previous_close:.2f} {currency}

🕐 Dernière mise à jour : {data['timestamp'].strftime('%H:%M:%S')}
"""

    await update.message.reply_text(message)


async def get_chart(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Commande /chart - Générer un graphique de l'évolution du prix"""
    if not context.args or len(context.args) < 1:
        await update.message.reply_text(
            "❌ Usage: /chart <SYMBOLE> [période]\n"
            "Périodes : 1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y\n"
            "Exemple : /chart AAPL 3mo"
        )
        return

    symbol = context.args[0].upper()
    period = context.args[1] if len(context.args) > 1 else '1mo'

    # Valider la période
    valid_periods = ['1d', '5d', '1mo', '3mo', '6mo', '1y', '2y', '5y', '10y']
    if period not in valid_periods:
        await update.message.reply_text(
            f"❌ Période invalide. Utilisez : {', '.join(valid_periods)}"
        )
        return

    await update.message.reply_text(f"📊 Génération du graphique pour {symbol}...")

    try:
        # Récupérer les données historiques
        ticker = yf.Ticker(symbol)
        hist = ticker.history(period=period)

        if hist.empty:
            await update.message.reply_text(
                f"❌ Aucune donnée disponible pour {symbol}.\n"
                "Vérifiez le symbole."
            )
            return

        # Créer le graphique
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
        plt.savefig(chart_filename, dpi=150, bbox_inches='tight')
        plt.close()

        # Envoyer le graphique
        with open(chart_filename, 'rb') as chart_file:
            await update.message.reply_photo(
                photo=chart_file,
                caption=f"📊 {symbol} - Période: {period}"
            )

        # Nettoyer le fichier temporaire
        os.remove(chart_filename)

    except Exception as e:
        logger.error(f"Erreur lors de la génération du graphique pour {symbol}: {e}")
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
    try:
        ticker = yf.Ticker(symbol)
        info = ticker.info
        if 'regularMarketPrice' not in info and 'currentPrice' not in info:
            await update.message.reply_text(
                f"❌ Action '{symbol}' non trouvée."
            )
            return
    except Exception as e:
        logger.error(f"Erreur lors de la vérification de {symbol}: {e}")
        await update.message.reply_text(
            f"❌ Impossible de vérifier l'action {symbol}."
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
                ticker = yf.Ticker(alert['symbol'])
                info = ticker.info
                current_price = info.get('currentPrice') or info.get('regularMarketPrice', 0)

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
                        f"💰 Prix actuel : {current_price}\n"
                    )
                    await context.bot.send_message(chat_id=user_id, text=message)
                    alerts_to_remove.append(i)

            except Exception as e:
                logger.error(f"Erreur lors de la vérification de l'alerte {alert}: {e}")

        # Supprimer les alertes déclenchées
        for index in reversed(alerts_to_remove):
            alert_manager.remove_alert(user_id, index)


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Gestionnaire de messages pour debug"""
    logger.info(f"Message reçu: {update.message.text if update.message else 'No message'}")
    logger.info(f"User: {update.effective_user.id if update.effective_user else 'Unknown'}")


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

    # Ajouter un handler pour tous les messages non-commandes (debug)
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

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
