import requests
from bs4 import BeautifulSoup
import datetime

# --- CONFIGURATION ---
# Garde ton URL ici
DISCORD_WEBHOOK_URL = "TON_URL_WEBHOOK_ICI"

def get_nba_data():
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; rv:10.0) Gecko/20100101 Firefox/89.0"
    }
    
    try:
        # 1. Récupération des Lineups sur Rotowire
        print("Analyse de Rotowire en cours...")
        r_response = requests.get("https://www.rotowire.com/basketball/nba-lineups.php", headers=headers)
        r_soup = BeautifulSoup(r_response.text, 'html.parser')
        
        # On cherche les lignes qui contiennent "Starter" et on récupère les noms
        starters = []
        # On cherche dans les tables de la page
        rows = r_soup.find_all('tr')
        for row in rows:
            text = row.get_text().lower()
            if 'starter' in text:
                # On essaie de trouver le nom du joueur dans cette ligne
                # Cette partie peut varier selon la structure exacte du tableau
                cells = row.find_all('td')
                if cells:
                    # Généralement le nom est dans la première ou deuxième cellule
                    name = cells[1].get_text(strip=True)
                    if name and name != "Player": 
                        starters.append(name)

        # 2. Récupération des scores sur Statspace
        print(f"Analyse de Statspace pour {len(starters)} joueurs...")
        s_response = requests.get("https://statspace.com/", headers=headers)
        s_soup = BeautifulSoup(s_response.text, 'html.parser')
        
        report = f"🏀 **Analyse des Lineups - {datetime.date.today().strftime('%d %B %Y')}\n\n"
        
        found_any = False
        for player in starters[:10]: # On limite aux 10 premiers pour ne pas saturer Discord
            # On cherche le joueur dans le tableau de Statspace
            # Ici on cherche une ligne qui contient le nom du joueur
            player_row = s_soup.find('tr', string=lambda x: x and player.lower() in x.lower())
            
            if player_row:
                # On cherche la valeur dans la colonne DK
                # (Note: Le scraping précis dépend de la position exacte de la colonne)
                # Pour l'instant, on va afficher que le joueur est trouvé
                report += f"- **{player}** : *Score en analyse*\n"
                found_any = True
            else:
                # Si non trouvé, on affiche quand même qu'il est Starter
                report += f"- **{player}** : *En attente de score*\n"
                found_any = True

        if not found_any:
            report += "⚠️ Aucun joueur actif détecté pour le moment."
        else:
            report += "\n💡 *Note : Les scores sont basés sur les projections DK.*"

        return report

    except Exception as e:
        return f"⚠️ Erreur lors de l'analyse : {e}"

def send_to_discord(message):
    data = {"content": message}
    response = requests.post(DISCORD_WEBHOOK_URL, json=data)
    if response.status_code == 204 or response.status_code == 200:
        print("Analyse envoyée avec succès !")
    else:
        print(f"Erreur d'envoi : {response.status_code}")

if __name__ == "__main__":
    print("Démarrage de l'agent NBA...")
    updates = get_nba_data()
    print(f"Résultat :\n{updates}")
    send_to_discord(updates)
