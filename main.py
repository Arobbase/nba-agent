import requests
from bs4 import BeautifulSoup
import datetime

# --- CONFIGURATION ---
DISCORD_WEBHOOK_URL = "TON_URL_WEBHOOK_ICI"

def get_nba_data():
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; rv:10.0) Gecko/20100101 Firefox/89.0"
    }
    
    try:
        print("Connexion à Rotowire...")
        r_response = requests.get("https://www.rotowire.com/basketball/nba-lineups.php", headers=headers)
        r_soup = BeautifulSoup(r_response.text, 'html.parser')
        
        # --- DEBUG ---
        # On va afficher le nombre de lignes trouvées pour savoir si la page est bien chargée
        rows = r_soup.find_all('tr')
        print(f"Nombre de lignes détectées sur la page : {len(rows)}")
        
        if len(rows) == 0:
            return "⚠️ Le site ne semble pas avoir chargé de données. Vérifiez si le site bloque les robots."

        starters = []
        for row in rows:
            text = row.get_text().lower()
            # On cherche "starter" dans les lignes
            if 'starter' in text:
                cells = row.find_all('td')
                if cells:
                    # On récupère le nom du joueur
                    name = cells[1].get_text(strip=True)
                    if name and name != "Player":
                        starters.append(name)
        
        print(f"Joueurs détectés : {starters}")

        # 2. Récupération des scores sur Statspace
        s_response = requests.get("https://statspace.com/", headers=headers)
        s_soup = BeautifulSoup(s_response.text, 'html.parser')
        
        report = f"🏀 **Analyse des Lineups - {datetime.date.today().strftime('%d %B %Y')}\n\n"
        
        if not starters:
            report += "Aucun Starter détecté pour le moment sur la page Rotowire."
        else:
            report += "🌟 **Starters détectés :**\n"
            for player in starters[:10]:
                report += f"- {player}\n"
            
            report += "\n💡 *Le script a bien identifié les joueurs. Prochaine étape : lier les scores de Statspace.*"
        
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
    print("Démarrage de l'agent...")
    updates = get_nba_data()
    print(f"Résultat : {updates}")
    send_to_discord(updates)
