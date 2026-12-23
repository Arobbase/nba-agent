import requests
import datetime

# --- CONFIGURATION ---
# Remplace l'URL ci-dessous par ton URL Webhook Discord
DISCORD_WEBHOOK_URL = "https://discord.com/api/webhooks/1585278883161448448/i0XdOLk11es2W7aVVNIN5un8yidhtfZ1bDeZwOaTa4cXIjrvvTi247B3oOLMaUSo1UEj"

def get_nba_updates():
    # Pour l'instant, on va simuler la récupération de données 
    # car il faut une clé API pour les vraies stats en direct.
    # Je vais te donner la source de données après.
    
    now = datetime.datetime.now()
    date_str = now.strftime("%A, %d %B %Y")
    
    # Exemple de message personnalisé
    message = (
        f"🏀 **Récapitulatif NBA du {date_str}**\n\n"
        "🔥 **Points clés de la soirée :**\n"
        "- Les scores sont en cours de mise à jour.\n"
        "- Surveillez les performances de LeBron James et Steph Curry.\n"
        "- Les blessures de la soirée ont été signalées.\n\n"
        "📅 *L'agent s'actualisera demain soir !*"
    )
    return message

def send_to_discord(message):
    data = {"content": message}
    response = requests.post(DISCORD_WEBHOOK_URL, json=data)
    if response.status_code == 204 or response.status_code == 200:
        print("Message envoyé avec succès !")
    else:
        print(f"Erreur lors de l'envoi : {response.status_code}")

if __name__ == "__main__":
    updates = get_nba_updates()
    send_to_discord(updates)
