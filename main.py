import requests
from bs4 import BeautifulSoup
import datetime

# --- CONFIGURATION ---
DISCORD_WEBHOOK_URL = "https://discord.com/api/webhooks/1585278883161448448/i0XdOLk11es2W7aVVNIN5un8yidhtfZ1bDeZwOaTa4cXIjrvvTi247B3oOLMaUSo1UEj"

def get_rotowire_data():
    headers = {"User-Agent": "Mozilla-5.0 (Macintosh; rv:10.0) Gecko/20100101 Firefox-89.0"}
    try:
        r = requests.get("https://www.rotowire.com/basketball/nba-odds.php", headers=headers)
        soup = BeautifulSoup(r.text, 'html.parser')
        matches = []
        rows = soup.find_all('tr')
        for row in rows:
            cells = row.find_all('td')
            if len(cells) >= 3 and "o/u" in row.get_text().lower():
                text = row.get_text(strip=True)
                parts = text.split()
                if "by" in parts and "o/u" in parts:
                    idx_by = parts.index("by")
                    idx_ou = parts.index("o/u")
                    match_name = " ".join(parts[:2])
                    fav = parts[idx_by-1]
                    spread = parts[idx_by+1]
                    total = parts[idx_ou+1]
                    matches.append({"name": match_name, "fav": fav, "spread": spread, "total": total})
        return matches
    except:
        return []

def get_statspace_data():
    headers = {"User-Agent": "Mozilla-5.0 (Macintosh; rv:10.0) Gecko/20100101 Firefox-89.0"}
    try:
        r = requests.get("https://statspace.com/?sort=dk&view=wide", headers=headers)
        soup = BeautifulSoup(r.text, 'html.parser')
        rows = soup.find_all('tr')
        players = []
        for row in rows:
            cells = row.find_all('td')
            if len(cells) >= 2:
                name = cells[0].get_text(strip=True)
                score = cells[1].get_text(strip=True)
                if name and name != "Player":
                    players.append({"name": name, "score": score})
        # On trie par score (en essayant de convertir en nombre)
        players.sort(key=lambda x: int(x['score'].replace('.','')) if x['score'].isdigit() else 0, reverse=True)
        return players
    except:
        return []

def analyze_and_report():
    print("Analyse en cours...")
    
    # 1. Analyse des Matchs
    matches = get_rotowire_data()
    report = f"🏀 **Analyse des Matchs du {datetime.date.today().strftime('%d %B %Y')}\n\n"
    
    if not matches:
        report += "⚠️ Aucune donnée de match trouvée.\n"
    else:
        report += "🏟️ **Opportunités de Match :**\n"
        for m in matches[:5]: # On montre les 5 premiers
            # Logique de détection
            is_high_score = "🔥 Haut Score" if int(m['total'].replace('.','')) > 225 else "⚖️ Standard"
            is_tight = "🎯 Serré" if int(m['spread'].replace('.','')) < 5 else "📊 Écart Important"
            
            report += f"- {m['name']} | {is_tight} | {is_high_score} | Favori: {m['fav']} ({m['spread']})\n"

    # 2. Sélection des 20 Joueurs
    report += "\n👤 **Top 20 Joueurs (Statspace) :**\n"
    players = get_statspace_data()
    
    if players:
        for p in players[:20]:
            report += f"- {p['name']} : {p['score']}\n"
    else:
        report += "*(Aucun joueur trouvé sur Statspace)*"
    
    return report

def send_to_discord(message):
    if "TON_URL_WEBHOOK_ICI" in DISCORD_WEBHOOK_URL:
        print("ERREUR : Ajoute ton URL Discord !")
        return
    try:
        # On s'assure que le message n'est pas trop long pour Discord
        if len(message) > 2000:
            message = message[:1900] + "..."
        response = requests.post(DISCORD_WEBHOOK_URL, json={"content": message})
        if response.status_code == 200 or response.status_code == 204:
            print("Analyse envoyée avec succès !")
        else:
            print(f"Erreur Discord : {response.status_code}")
    except Exception as e:
        print(f"Erreur d'envoi : {e}")

if __name__ == "__main__":
    print("Démarrage de l'Agent Analyse...")
    report = analyze_and_report()
    print(f"Résultat : \n{report}")
    send_to_discord(report)
