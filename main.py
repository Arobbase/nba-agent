import requests
from bs4 import BeautifulSoup
import datetime
import time

# --- CONFIGURATION ---
# REMPLACE BIEN CETTE LIGNE PAR TON RÉEL LIENC DISCORD
DISCORD_WEBHOOK_URL = "https://discord.com/api/webhooks/1585278883161448448/i0XdOLk11es2W7aVVNIN5un8yidhtfZ1bDeZwOaTa4cXIjrvvTi247B3oOLMaUSo1UEj"

def get_stats_from_statspace():
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; rv:10.0) Gecko/20100101 Firefox/89.0"
    }
    # Utilisation de la page précise que tu as fournie
    url = "https://statspace.com/?sort=dk&view=wide"
    
    print(f"Tentative de récupération des scores sur : {url}")
    try:
        response = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # DEBUG : On regarde combien de lignes le robot voit
        rows = soup.find_all('tr')
        print(f"Nombre de lignes détectées par le robot : {len(rows)}")
        
        stats_map = {}
        
        # On parcourt les lignes pour trouver les noms et les scores DK
        for row in rows:
            cells = row.find_all('td')
            if len(cells) > 1:
                # On essaie de récupérer le nom (souvent la 1ère colonne)
                name_text = cells[0].get_text(strip=True)
                
                # On cherche la colonne DK
                dk_value = "N/A"
                for cell in cells:
                    if "DK" in cell.get_text():
                        # On nettoie la valeur (on enlève "DK" et les espaces)
                        dk_value = cell.get_text(strip=True).replace("DK", "").strip()
                        break
                
                if name_text and name_text != "Player":
                    # On stocke en minuscule pour faciliter la comparaison
                    stats_map[name_text.lower()] = dk_value
        
        return stats_map
    except Exception as e:
        print(f"Erreur lors du scraping de Statspace : {e}")
        return {}

def get_nba_data():
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; rv:10.0) Gecko/20100101 Firefox/89.0"
    }
    
    try:
        print("Analyse de Basketball Monster...")
        r_response = requests.get("https://basketballmonster.com/nbalineups.aspx", headers=headers)
        r_soup = BeautifulSoup(r_ponse.text, 'html.parser')
        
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
        
        print(f"Starters identifiés : {starters}")

        # On appelle la fonction pour Stats
        stats_map = get_stats_from_statspace()
        
        report = f"🏀 **NBA Lineup & Opportunity Report**\n\n"
        
        if not starters:
            report += "⚠️ Aucun Starter détecté sur Basketball Monster."
        else:
            report += "📋 **Starters identifiés :**\n"
            for s in starters[:15]:
                report += f"- {s}\n"
            
            report += "\n🔥 **Analyse des Scores (DK) :**\n"
            found_any = False
            
            for s in starters:
                # On cherche si le nom du starter existe dans la base Statspace
                found_score = False
                for name_in_stats, score in stats_map.items():
                    # Correspondance intelligente (si le nom est contenu dans la chaîne)
                    if s.lower() in name_in_stats or name_in_stats in s.lower():
                        report += f"✅ **{s}** : {score}\n"
                        found_score = True
                        break
                
                if not found_score:
                    # Si on ne trouve pas le score, on affiche quand même le nom
                    report += f"- {s} : *Score non trouvé*\n"
                    found_any = False # On ne met pas faux ici, juste pour le log
            
            if not found_any:
                report += "\n⚠️ Aucun score matching trouvé pour les joueurs actuels."
            
            report += "\n💡 *Source : Basketball Monster / Statspace*"
        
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
    print(f"Résultat envoyé : \n{updates}")
    send_to_discord(updates)
