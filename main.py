import requests
from bs4 import BeautifulSoup
import datetime

# --- CONFIGURATION ---
DISCORD_WEBHOOK_URL = "https://discord.com/api/webhooks/1585278883161448448/i0XdOLk11es2W7aVVNIN5un8yidhtfZ1bDeZwOaTa4cXIjrvvTi247B3oOLMaUSo1UEj"

def get_nba_data():
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; rv:10.0) Gecko/20100101 Firefox/89.0"
    }
    
    try:
        print("Analyse de Basketball Monster en cours...")
        # On va chercher les lignes de départ
        r_response = requests.get("https://basketballmonster.com/nbalineups.aspx", headers=headers)
        r_soup = BeautifulSoup(r_response.text, 'html.parser')
        
        # Débogage : On regarde combien de lignes sont trouvées
        rows = r_soup.find_all('tr')
        print(f"Nombre de lignes détectées : {len(rows)}")
        
        starters = []
        for row in rows:
            # On cherche les lignes qui contiennent des noms de joueurs
            cells = row.find_all('td')
            if cells:
                # On essaie de récupérer le texte de la cellule (nom du joueur)
                name = cells[0].get_text(strip=True)
                # On filtre pour ne prendre que les noms (évite les titres de colonnes)
                if name and len(name) > 2 and name != "Player":
                    starters.append(name)
        
        print(f"Joueurs trouvés : {starters[:10]}") # On affiche les 10 premiers

        report = f"🏀 **Analyse des Lineups - {datetime.date.today().strftime('%d %B %Y')}\n\n"
        
        if not starters:
            report += "⚠️ Aucun joueur détecté sur Basketball Monster pour le moment."
        else:
            report += "🌟 **Starters détectés :**\n"
            # On affiche les 10 premiers pour ne pas encombrer Discord
            for player in starters[:10]:
                report += f"- {player}\n"
            
            report += "\n💡 *Le robot a réussi à lire les lignes. Prochaine étape : Connecter les scores de Statspace.*"
        
        return report

    except Exception as e:
        return f"⚠️ Erreur lors de l'analyse : {e}"

def send_to_discord(message):
    # Sécurité pour éviter l'erreur si l'URL est mal copiée
    if "https://discord.com/api/webhooks/1585278883161448448/i0XdOLk11es2W7aVVNIN5un8yidhtfZ1bDeZwOaTa4cXIjrvvTi247B3oOLMaUSo1UEj" in DISCORD_WEBHOOK_URL:
        print("ERREUR : Tu as oublié de mettre ton URL Discord dans le code !")
        return

    data = {"content": message}
    response = requests.post(DISCORD_WEBHOOK_URL, json=data)
    if response.status_code == 204 or response.status_code == 200:
        print("Analyse envoyée avec succès !")
    else:
        print(f"Erreur d'envoi : {response.status_code}")

if __name__ == "__main__":
    print("Démarrage de l'agent...")
    updates = get_nba_data()
    print(f"Résultat : \n{updates}")
    send_to_discord(updates)
