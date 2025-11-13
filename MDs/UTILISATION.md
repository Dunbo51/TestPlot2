# Guide d'Utilisation

## Vue d'ensemble

Ce bot Telegram vous permet de suivre les cours des actions boursières en temps réel, de générer des graphiques et de créer des alertes de prix.

## Commandes disponibles

### 📌 /start

Affiche le message de bienvenue et la liste des commandes.

**Utilisation :**
```
/start
```

---

### 📚 /help

Affiche l'aide détaillée avec toutes les commandes et des exemples.

**Utilisation :**
```
/help
```

---

### 💰 /price - Obtenir le prix actuel

Récupère le prix actuel d'une action avec les informations suivantes :
- Prix actuel
- Variation par rapport à la clôture précédente
- Variation en pourcentage
- Nom complet de l'entreprise

**Syntaxe :**
```
/price <SYMBOLE>
```

**Exemples :**
```
/price AAPL        # Apple
/price TSLA        # Tesla
/price MSFT        # Microsoft
/price GOOGL       # Alphabet (Google)
/price AMZN        # Amazon
/price MC.PA       # LVMH (Paris)
/price OR.PA       # L'Oréal (Paris)
```

**Symboles des actions :**
- **Actions américaines** : Utilisez le symbole directement (AAPL, TSLA, etc.)
- **Actions françaises** : Ajoutez `.PA` pour Paris (MC.PA, OR.PA, etc.)
- **Actions européennes** : Ajoutez le suffixe du marché (.DE pour Allemagne, .L pour Londres, etc.)

---

### 📊 /chart - Générer un graphique

Génère un graphique montrant l'évolution du prix d'une action sur une période donnée.

**Syntaxe :**
```
/chart <SYMBOLE> [période]
```

**Périodes disponibles :**
- `1d` : 1 jour
- `5d` : 5 jours
- `1mo` : 1 mois (par défaut)
- `3mo` : 3 mois
- `6mo` : 6 mois
- `1y` : 1 an
- `2y` : 2 ans
- `5y` : 5 ans

**Exemples :**
```
/chart AAPL           # Apple, 1 mois (par défaut)
/chart TSLA 1y        # Tesla, 1 an
/chart MSFT 3mo       # Microsoft, 3 mois
/chart GOOGL 5y       # Google, 5 ans
```

**Format du graphique :**
- Le graphique montre le prix de clôture
- Les dates sont affichées sur l'axe horizontal
- Le prix est affiché sur l'axe vertical
- Une zone colorée montre visuellement l'évolution

---

### 🔔 /alert - Créer une alerte de prix

Crée une alerte qui vous notifiera quand une action atteint un prix cible.

**Syntaxe :**
```
/alert <SYMBOLE> <above|below> <PRIX>
```

**Conditions :**
- `above` : Alerte quand le prix **dépasse** le seuil
- `below` : Alerte quand le prix **passe sous** le seuil

**Exemples :**
```
/alert AAPL above 180      # Alerte si Apple dépasse 180$
/alert TSLA below 200      # Alerte si Tesla passe sous 200$
/alert MSFT above 400      # Alerte si Microsoft dépasse 400$
/alert GOOGL below 130     # Alerte si Google passe sous 130$
```

**Fonctionnement des alertes :**
- Les alertes sont vérifiées **toutes les 5 minutes**
- Quand une alerte est déclenchée, vous recevez une **notification Telegram**
- L'alerte est **automatiquement supprimée** après déclenchement
- Vous pouvez créer **plusieurs alertes** pour différentes actions

---

### 📋 /listalerts - Voir vos alertes

Affiche toutes vos alertes actives avec leur index.

**Utilisation :**
```
/listalerts
```

**Exemple de réponse :**
```
🔔 Vos alertes actives :
━━━━━━━━━━━━━━━━━━━━
0. AAPL au-dessus de 180.0
1. TSLA en dessous de 200.0
2. MSFT au-dessus de 400.0

💡 Utilisez /removealert <index> pour supprimer une alerte
```

---

### 🗑️ /removealert - Supprimer une alerte

Supprime une alerte par son index (numéro).

**Syntaxe :**
```
/removealert <INDEX>
```

**Exemples :**
```
/removealert 0    # Supprime l'alerte n°0
/removealert 1    # Supprime l'alerte n°1
```

**Note :** Utilisez `/listalerts` pour voir les index de vos alertes.

---

## Cas d'usage pratiques

### Suivre une action favorite

```
/price AAPL
/chart AAPL 1y
```

### Surveiller un point d'entrée

Vous voulez acheter Tesla si le prix passe sous 200$ :
```
/alert TSLA below 200
```

### Surveiller un point de sortie

Vous possédez Apple et voulez vendre si ça dépasse 180$ :
```
/alert AAPL above 180
```

### Analyser plusieurs périodes

```
/chart MSFT 1mo
/chart MSFT 3mo
/chart MSFT 1y
```

### Gérer ses alertes

```
/listalerts              # Voir toutes les alertes
/removealert 0           # Supprimer l'alerte n°0
/alert GOOGL above 140   # Créer une nouvelle alerte
```

---

## Symboles d'actions populaires

### 🇺🇸 Tech américaine (NASDAQ)
- **AAPL** : Apple
- **MSFT** : Microsoft
- **GOOGL** : Alphabet (Google)
- **AMZN** : Amazon
- **TSLA** : Tesla
- **META** : Meta (Facebook)
- **NVDA** : Nvidia
- **NFLX** : Netflix

### 🇺🇸 Finance américaine (NYSE)
- **JPM** : JPMorgan Chase
- **BAC** : Bank of America
- **V** : Visa
- **MA** : Mastercard

### 🇫🇷 Actions françaises (Euronext Paris)
- **MC.PA** : LVMH
- **OR.PA** : L'Oréal
- **AI.PA** : Air Liquide
- **SAN.PA** : Sanofi
- **TTE.PA** : TotalEnergies

### 🇪🇺 Actions européennes
- **SAP.DE** : SAP (Allemagne)
- **SIE.DE** : Siemens (Allemagne)
- **ASML.AS** : ASML (Pays-Bas)
- **NESN.SW** : Nestlé (Suisse)

---

## Astuces et conseils

### Trouver le symbole d'une action

1. Recherchez sur **Yahoo Finance** : https://finance.yahoo.com/
2. Tapez le nom de l'entreprise
3. Le symbole est affiché en haut à gauche (ex: "AAPL" pour Apple)

### Fréquence de mise à jour

- Les prix sont mis à jour en **temps réel** avec un léger délai (15-20 minutes pour les marchés gratuits)
- Les alertes sont vérifiées **toutes les 5 minutes**

### Limites

- Pas de limite sur le nombre de requêtes `/price` ou `/chart`
- Nombre illimité d'alertes (mais soyez raisonnable !)
- Les graphiques sont générés à la demande

### Confidentialité

- Vos alertes sont stockées **localement** sur le serveur du bot
- Aucune donnée n'est partagée avec des tiers
- Seul votre ID Telegram est utilisé pour identifier vos alertes

---

## Erreurs courantes

### "Action non trouvée"

Vérifiez que :
- Le symbole est correct (ex: AAPL, pas APPLE)
- Vous avez ajouté le suffixe pour les marchés non-américains (ex: MC.PA, pas MC)

### "Aucune donnée disponible"

Possible si :
- L'action a été récemment introduite en bourse
- Le symbole est incorrect
- Le marché est fermé depuis longtemps

### "Erreur lors de la récupération"

Cela peut arriver si :
- Yahoo Finance est temporairement indisponible
- Votre connexion Internet a un problème
- Réessayez dans quelques instants

---

## Support

Pour toute question ou problème :
1. Consultez la [FAQ](FAQ.md)
2. Vérifiez l'[Installation](INSTALLATION.md)
3. Consultez l'[Architecture](ARCHITECTURE.md) pour comprendre le code
