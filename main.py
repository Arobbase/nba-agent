import requests
from bs4 import BeautifulSoup
import datetime

# --- CONFIGURATION ---
DISCORD_WEBHOOK_URL = "https://discord.com/api/webhooks/1585278883161448448/i0XdOLk11es2W7aVVNIN5un8yidhtfZ1bDeZwOaTa4cXIjrvvTi247B3oOLMaUSo1UEj"

def get_stats_from_statspace():
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; rv:10.0) Gecko/20100101 Firefox/89.0"
    }
    try:
        r = requests.get("https://statspace.com/", headers=headers)
        soup = BeautifulSoup(r.text, 'html.parser')
        stats_data = {}
        
        # On cherche les lignes du tableau de scores
        rows = soup.find_all('tr')
        for row in rows:
            cells = row.find_all('td')
            if len(cells) > 1:
                name_cell = cells[0].get_text(strip=True)
                # On cherche la cellule qui contient "DK"
                dk_value = ""
                for cell in cells:
                    if "DK" in cell.get_text():
                        dk_value = cell.get_text(strip=True).replace("DK", "").strip()
                        break
                
                if name_cell and dk_value:
                    # On stocke le nom (en minuscule pour faciliter la recherche)
                    stats_data[name_cell.lower()] = dk_value
        return stats_data
    except Exception as e:
        print(f"Erreur Statspace : {e}")
        return {}

def get_nba_data():
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; rv:10.0) Gecko/20100101 Firefox/89.0"
    }
    
    try:
        print("Analyse de Basketball Monster...")
        r_response = requests.get("https://basketballmonster.com/nbalineups.aspx", headers=headers)
        r_soup = BeautifulSoup(r_response.text, 'html.parser')
        
        rows = r_soup.find_all('tr')
        starters = []
        for row in rows:
            cells = row.find_all('td')
            if cells:
                row_text = [cell.get_text(strip=True) for cell in cells]
                for text in row_text:
                    if len(text) > 3 and text not in ["Player", "Team", "Status", "Position"]:
                        if text not in starters:
                            starters.append(text)
                            break
        
        print(f"Starters détectés : {starters}")

        print("Récupération des scores sur Statspace...")
        stats_map = get_stats_from_statspace()

        report = f"🏀 **NBA Lineup & Opportunity Report**\n\n"
        
        if not starters:
            report += "⚠️ Aucun joueur détecté sur Basketball Monster."
        else:
            report += "📋 **Lineups Détectées :**\n"
            for s in starters[:15]:
                report += f"- {s}\n"
            
            report += "\n🔥 **Opportunités (Outsiders / High Score) :**\n"
            found_opportunities = False
            
            # On compare chaque starter avec les données de Statspace
            for s in starters:
                for name_in_stats, score in stats_map.items():
                    # Si le nom du starter est contenu dans le nom de Statspace (ou inversement)
                    if s.lower() in name_in_stats or name_in_stats in s.lower():
                        report += f"✅ **{s}** : {score} DK\n"
                        found_opportunities = True
                        break
            
            if not found_opportunities:
                report += "*(Aucun score matching trouvé pour les starters actuels)*"
            
            report += "\n💡 *Note : Les scores proviennent de la colonne DK sur Statspace.*"
        
        return report

    except Exception as e:
        return f"⚠️ Erreur lors de l'analyse : {e}"

def send_to_discord(message):
    if "TON_URL_WEBHOOK_ICI" in DISCORD_WEBHOOK_URL:
        print("ERREUR : Ajoute ton URL Discord !")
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
