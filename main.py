import requests
from bs4 import BeautifulSoup
import datetime

# --- CONFIGURATION ---
# REMPLACE BIEN CETTE LIGNE PAR TON RÉEL LIENC DISCORD
DISCORD_WEBHOOK_URL = "https://discord.com/api/webhooks/1585278883161448448/i0XdOLk11es2W7aVVNIN5un8yidhtfZ1bDeZwOaTa4cXIjrvvTi247B3oOLMaUSo1UEj"

def get_nba_data():
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; rv:10.0) Gecko/20100101 Firefox/89.0"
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
                    if len(text) > 3 and text notin ["Player", "Team", "Status", "Position"]:
                        if text not in starters:
                            starters.append(text)
                            break

        # 2. Récupération des Odds (Rotowire)
        print("Analyse des Odds (Spread/Over-Under)...")
        r_odds = requests.get("https://www.rotowire.com/basketball/nba-odds.php", headers=headers)
        soup_odds = BeautifulSoup(r_odds.text, 'html.parser')
        
        # On cherche les lignes qui contiennent les chiffres des cotes
        # Note : On cherche les lignes qui contiennent "Spread" ou "Total"
        odds_data = []
        rows_odds = soup_odds.find_all('tr')
        for row in rows_odds:
            cells = row.find_all('td')
            if len(cells) > 1:
                text = row.get_text().lower()
                if "spread" in text or "over" in text or "total" in text:
                    # On tente d'extraire les infos de la ligne
                    # Cela dépendra de la structure exacte du tableau de Rotowire
                    # On va simplement vérifier si la ligne contient des chiffres
                    pass # Pour garder le code propre, on va voir si on arrive à isoler les noms d'équipes

        # On va construire le rapport
        report = f"🏀 **Analyse de Match : {datetime.date.today().strftime('%d %B %Y')}\n\n"
        
        if not starters:
            report += "⚠️ Aucune Lineup détectée pour le moment."
        else:
            report += "📋 **Starters détectés :**\n"
            # Affichage des 15 premiers noms
            for s in starters[:15]:
                report += f"- {s}\n"
            
            # Section des Odds (on va simplifier pour que ça marche à coup sûr)
            report += "\n📊 **Analyse des Marchés (Rotowire) :**\n"
            report += "*(Analyse des lignes en cours...)*\n"
            # Ici, nous ajouterons la ligne de code précise une fois que nous aurons testé le format du tableau
            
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
