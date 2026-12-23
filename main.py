import requests
from bs4 import BeautifulSoup
import datetime

# --- CONFIGURATION ---
# REMPLACE BIEN CETTE LIGNE PAR TON RÉEL LIENC DISCORD
DISCORD_WEBHOOK_URL = "https://discord.com/api/webhooks/1585278883161448448/i0XdOLk11es2W7aVVNIN5un8yidhtfZ1bDeZwOaTa4cXIjrvvTi247B3oOLMaUSo1UEj"

def get_odds_data():
    headers = {
        "User-Agent": "Mozilla-5.0 (Macintosh; rv:10.0) Gecko/20100101 Firefox-89.0"
    }
    try:
        r_odds = requests.get("https://www.rotowire.com/basketball/nba-odds.php", headers=headers)
        soup_odds = BeautifulSoup(r_odds.text, 'html.parser')
        
        odds_list = []
        rows = soup_odds.find_all('tr')
        
        for row in rows:
            cells = row.find_all('td')
            if len(cells) >= 3:
                text_content = row.get_text(strip=True)
                # On cherche si la ligne contient "o/u" ou "by"
                if "o/u" in text_content.lower() and "by" in text_content.lower():
                    parts = text_content.split()
                    
                    # Extraction intelligente
                    # On cherche la position de "by" et "o/u"
                    try:
                        idx_by = -1
                        idx_ou = -1
                        for i, p in enumerate(parts):
                            if p.lower() == "by": idx_by = i
                            if p.lower() == "o/u": idx_ou = i
                        
                        if idx_by != -1 and idx_ou != -1:
                            # Le favori est généralement juste avant "by"
                            favorite = parts[idx_by-1]
                            # Le spread est juste après "by"
                            spread = parts[idx_by+1]
                            # Le total est juste après "o/u"
                            total = parts[idx_ou+1]
                            
                            # On tente d'identifier le match (les deux premiers mots avant le "9:00 PM")
                            # Mais pour faire simple, on garde la partie avant le "9:00"
                            match_info = " ".join(parts[:2])
                            
                            odds_list.append(f"🏟️ {match_info} | Favori: {favorite} | Spread: {spread} | Total: {total}")
                    except:
                        continue
        
        # On retourne les 5 premiers résultats pour ne pas surcharger
        return odds_list[:5]
    except Exception as e:
        return []

def get_nba_data():
    headers = {
        "User-Agent": "Mozilla-5.0 (Macintosh; rv:10.0) Gecko/20100101 Firefox-89.0"
    }
    
    try:
        # 1. Récupération des Lineups (Basketball Monster)
        print("Analyse des Lineups...")
        r_lineups = requests.get("https://basketballmonster.com/nbalineups.aspx", headers=headers)
        soup_lineups = BeautifulSoup(r_lineups.text, 'html.parser')
        
        starters = []
        rows = soup_lineups.find_all('tr')
        for row in rows:
            cells = row.find_all('td')
            if cells:
                row_text = [cell.get_text(strip=True) for cell in cells]
                for text in row_text:
                    if len(text) > 3 and text not in ["Player", "Team", "Status", "Position"]:
                        if text not in starters:
                            starters.append(text)
                            break

        # 2. Récupération des Odds (Rotowire)
        print("Analyse des Odds...")
        odds_info = get_odds_data()
        
        # Construction du rapport
        report = f"🏀 **Analyse de Match : {datetime.date.today().strftime('%d %B %Y')}\n\n"
        
        if not starters:
            report += "⚠️ Aucune Lineup détectée sur Basketball Monster."
        else:
            report += "📋 **Starters & Status :**\n"
            # On affiche les 15 premiers
            for s in starters[:15]:
                report += f"- {s}\n"
            
            report += "\n📊 **Analyse des Marchés (Rotowire) :**\n"
            if odds_info:
                for info in odds_info:
                    report += f"- {info}\n"
            else:
                report += "*(Aucune donnée de score trouvée sur la page)*\n"
            
            report += "\n💡 *Note : Utilisez ces données pour identifier les matchs à fort score (Over) ou serrés.*"
        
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
