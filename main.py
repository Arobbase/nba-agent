import requests
from bs4 import BeautifulSoup
import datetime

# --- CONFIGURATION ---
# REMPLACE BIEN CETTE LIGNE PAR TON RÉEL LIEN DISCORD
DISCORD_WEBHOOK_URL = "https://discord.com/api/webhooks/1585278883161448448/i0XdOLk11es2W7aVVNIN5un8yidhtfZ1bDeZwOaTa4cXIjrvvTi247B3oOLMaUSo1UEj"

def get_nba_data():
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; rv:10.0) Gecko/20100101 Firefox/89.0"
    }
    
    try:
        print("Analyse de Basketball Monster en cours...")
        r_response = requests.get("https://basketballmonster.com/nbalineups.aspx", headers=headers)
        r_soup = BeautifulSoup(r_response.text, 'html.parser')
        
        rows = r_soup.find_all('tr')
        print(f"Nombre de lignes détectées : {len(rows)}")
        
        starters = []
        for row in rows:
            cells = row.find_all('td')
            if cells:
                # On va vérifier le texte de TOUTES les colonnes pour trouver un nom
                row_text = [cell.get_text(strip=True) for cell in cells]
                # On cherche une cellule qui contient un nom (souvent la 2ème ou 3ème colonne)
                for text in row_text:
                    # On veut des noms qui ont plus de 3 lettres et ne sont pas des titres de colonnes
                    if len(text) > 3 and text not in ["Player", "Team", "Status", "Position"]:
                        if text not in starters:
                            starters.append(text)
                            break
        
        # On affiche ce qu'on a trouvé pour le debug
        print(f"Joueurs trouvés : {starters[:10]}")

        report = f"🏀 **Analyse des Lineups - {datetime.date.today().strftime('%d %B %Y')}\n\n"
        
        if not starters:
            report += "⚠️ Aucun joueur détecté sur Basketball Monster pour le moment."
        else:
            report += "🌟 **Starters détectés :**\n"
            # On affiche les 15 premiers pour avoir une bonne vue d'ensemble
            for player in starters[:15]:
                report += f"- {player}\n"
            
            report += "\n💡 *Le robot a réussi à lire les noms. Prochaine étape : Connecter les scores de Statspace.*"
        
        return report

    except Exception as e:
        return f"⚠️ Erreur lors de l'analyse : {e}"

def send_to_discord(message):
    # Sécurité pour éviter l'erreur si l'URL est mal copiée
    if "TON_URL_WEBHOOK_ICI" in DISCORD_WEBHOOK_URL:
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
