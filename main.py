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
                if "o/u" in text_content.lower() and "by" in text_content.lower():
                    parts = text_content.split()
                    try:
                        idx_by = -1
                        idx_ou = -1
                        for i, p in enumerate(parts):
                            if p.lower() == "by": idx_by = i
                            if p.lower() == "o/u": idx_ou = i
                        
                        if idx_by != -1 and idx_ou != -1:
                            match_info = " ".join(parts[:2])
                            favorite = parts[idx_by-1]
                            spread = parts[idx_by+1]
                            total = parts[idx_ou+1]
                            odds_list.append(f"{match_info} ➡️ **Favori:** {favorite} | **Spread:** {spread} | **Total:** {total}")
                    except:
                        continue
        return odds_list[:10] # On garde les 10 plus importants
    except Exception as e:
        return []

def get_nba_data():
    headers = {
        "User-Agent": "Mozilla-5.0 (Macintosh; rv:10.0) Gecko/20100101 Firefox-89.0"
    }
    
    try:
        # 1. Récupération des Lineups (Basketball Monster)
        print("Analyse des Lineups par équipe...")
        r_lineups = requests.get("https://basketballmonster.com/nbalineups.aspx", headers=headers)
        soup_lineups = BeautifulSoup(r_lineups.text, 'html.parser')
        
        rows = soup_lineups.find_all('tr')
        
        # On va organiser les joueurs par équipe
        teams_dict = {}
        
        for row in rows:
            cells = row.find_all('td')
            if cells:
                row_data = [c.get_text(strip=True) for c in cells]
                # On vérifie que c'est une ligne de joueur
                if len(row_data) > 1 and row_data[0] != "Player" and row_data[0] != "Team":
                    player_name = row_data[0]
                    team_name = row_data[1]
                    status = row_data[2]
                    
                    if player_name and team_name:
                        if team_name not in teams_dict:
                            teams_dict[team_name] = []
                        if "Out" not in status:
                            teams_dict[team_name].append(f"{player_name} ({status})")

        # Construction du rapport
        report = f"🏀 **Rapport Complet NBA : {datetime.date.today().strftime('%d %B %Y')}\n\n"
        
        if not teams_dict:
            report += "⚠️ Aucune donnée de Lineup disponible pour le moment."
        else:
            report += "📋 **Lineups par équipe :**\n"
            for team, players in teams_dict.items():
                report += f"**{team}**\n"
                for p in players[:10]: # On montre les 10 premiers par équipe
                    report += f"  - {p}\n"
            
            report += "\n📊 **Analyse des Marchés (Rotowire) :**\n"
            odds_info = get_odds_data()
            if odds_info:
                for info in odds_info:
                    report += f"- {info}\n"
            else:
                report += "*(Aucune donnée de score trouvée sur la page)*\n"
            
            report += "\n💡 *Note : Utilisez le Spread pour identifier le favori et le Total pour le score attendu.*"
        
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
