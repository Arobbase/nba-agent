import requests
from bs4 import BeautifulSoup
import datetime

# --- CONFIGURATION ---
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
                # On récupère le texte de toutes les cellules pour voir ce qu'on a
                row_text = [c.get_text(strip=True) for c in cells]
                full_text = " ".join(row_text).lower()
                
                # On cherche si la ligne contient des chiffres
                if any(char.isdigit() for char in full_text):
                    # Si elle contient un mot clé de pari, on la garde
                    if any(kw in full_text for kw in ["o/u", "by", "spread", "total"]):
                        # On garde la ligne brute pour voir ce que ça donne
                        odds_list.append(" ".join(row_text))
        
        # On limite à 10 pour ne pas saturer Discord
        return odds_list[:10]
    except Exception as e:
        print(f"Erreur Rotowire : {e}")
        return []

def get_nba_data():
    headers = {
        "User-Agent": "Mozilla-5.0 (Macintosh; rv:10.0) Gecko/20100101 Firefox-89.0"
    }
    
    try:
        # 1. Analyse des Lineups (Basketball Monster)
        print("Analyse des Lineups...")
        r_lineups = requests.get("https://basketballmonster.com/nbalineups.aspx", headers=headers)
        soup_lineups = BeautifulSoup(r_lineups.text, 'html.parser')
        
        rows = soup_lineups.find_all('tr')
        teams_dict = {}
        
        for row in rows:
            cells = row.find_all('td')
            if cells:
                row_data = [c.get_text(strip=True) for c in cells]
                if len(row_data) > 1 and row_data[0] != "Player" and row_data[0] != "Team":
                    player_name = row_data[0]
                    team_name = row_data[1]
                    status = row_data[2]
                    if player_name and team_name:
                        if team_name not in teams_dict:
                            teams_dict[team_name] = []
                        if "Out" not in status:
                            teams_dict[team_name].append(f"{player_name} ({status})")

        # 2. Analyse des Odds (Rotowire)
        print("Analyse des Odds...")
        odds_info = get_odds_data()
        
        # Construction du rapport
        report = f"🏀 **Analyse de Match : {datetime.date.today().strftime('%d %B %Y')}\n\n"
        
        if not teams_dict:
            report += "⚠️ Aucune Lineup détectée sur Basketball Monster."
        else:
            report += "📋 **Starters :**\n"
            for team, players in teams_dict.items():
                report += f"**{team}**\n"
                for p in players[:10]:
                    report += f"  - {p}\n"
            
            report += "\n📊 **Analyse des Marchés (Rotowire) :**\n"
            if odds_info:
                for info in odds_info:
                    report += f"- {info}\n"
            else:
                report += "*(Aucune donnée de score trouvée sur la page)*\n"
            
            report += "\n💡 *Note : Utilisez le Spread pour le favori et le Total pour le score.*"
        
        return report

    except Exception as e:
        return f"⚠️ Erreur lors de l'analyse : {e}"

def send_to_discord(message):
    if "TON_URL_WEBHOOK_ICI" in DISCORD_WEBHOOK_URL:
        print("ERREUR : Ajoute ton URL Discord !")
        return
    
    try:
        data = {"content": message}
        response = requests.post(DISCORD_WEBHOOK_URL, json=data)
        if response.status_code == 200 or response.status_code == 204:
            print("Analyse envoyée avec succès !")
        else:
            print(f"Erreur Discord : {response.status_code} - {response.text}")
    except Exception as e:
        print(f"Erreur de connexion : {e}")

if __name__ == "__main__":
    print("Démarrage de l'agent...")
    updates = get_nba_data()
    print(f"Résultat généré : \n{updates}")
    send_to_discord(updates)
