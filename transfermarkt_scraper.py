"""Scraper Transfermarkt.fr — infos joueurs, clubs, valeurs marchandes.

Utilise BeautifulSoup pour parser les pages HTML publiques de transfermarkt.fr.
Headers navigateur obligatoires (ils bloquent les User-Agent Python par défaut).
"""
import re
import requests
from bs4 import BeautifulSoup

BASE = "https://www.transfermarkt.fr"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept-Language": "fr-FR,fr;q=0.9,en;q=0.8",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}


def search_player(name: str) -> dict | None:
    """Cherche un joueur sur transfermarkt.fr et renvoie ses infos principales."""
    try:
        url = f"{BASE}/schnellsuche/ergebnis/schnellsuche"
        r = requests.get(url, headers=HEADERS, params={"query": name}, timeout=10)
        if r.status_code != 200:
            return None

        soup = BeautifulSoup(r.text, "html.parser")

        # Premier résultat joueur dans la table
        table = soup.find("table", class_="items")
        if not table:
            return None

        first_row = table.find("tbody").find("tr") if table.find("tbody") else None
        if not first_row:
            return None

        # Lien vers la page joueur
        link_tag = first_row.find("a", href=re.compile(r"/profil/spieler/"))
        if not link_tag:
            return None

        player_url = BASE + link_tag.get("href")
        player_name = link_tag.get_text(strip=True)

        return fetch_player_page(player_url, player_name)
    except Exception as e:
        return {"error": f"Erreur Transfermarkt search : {e}"}


def fetch_player_page(url: str, fallback_name: str = "") -> dict:
    """Parse la page profil d'un joueur."""
    try:
        r = requests.get(url, headers=HEADERS, timeout=10)
        if r.status_code != 200:
            return {"error": f"HTTP {r.status_code} sur {url}"}

        soup = BeautifulSoup(r.text, "html.parser")
        info = {"source": url, "nom": fallback_name}

        # Nom complet
        h1 = soup.find("h1", class_="data-header__headline-wrapper")
        if h1:
            info["nom"] = h1.get_text(" ", strip=True)

        # Infos structurées (club, poste, âge, etc.)
        for item in soup.find_all("li", class_="data-header__label"):
            label = item.find("span", class_="data-header__label")
            content = item.find("span", class_="data-header__content")
            if label and content:
                key = label.get_text(strip=True).rstrip(":").lower()
                val = content.get_text(" ", strip=True)
                info[key] = val

        # Valeur marchande
        mv = soup.find("a", class_="data-header__market-value-wrapper")
        if mv:
            info["valeur_marchande"] = mv.get_text(" ", strip=True)

        # Club actuel
        club = soup.find("span", class_="data-header__club")
        if club:
            info["club"] = club.get_text(strip=True)

        return info
    except Exception as e:
        return {"error": f"Erreur fetch player page : {e}"}


def format_player_info(info: dict) -> str:
    """Transforme le dict en texte lisible pour le prompt LLM."""
    if not info or info.get("error"):
        return ""
    lines = [f"=== TRANSFERMARKT.FR — {info.get('nom', 'Joueur')} ==="]
    for key in ["club", "poste", "âge", "date de naissance", "nationalité", "taille",
                "pied", "contrat jusqu'à", "valeur_marchande", "source"]:
        if key in info:
            lines.append(f"- {key.capitalize()} : {info[key]}")
    # Ajouter les autres clés non vues
    for key, val in info.items():
        if key not in ["nom", "club", "poste", "âge", "date de naissance", "nationalité",
                       "taille", "pied", "contrat jusqu'à", "valeur_marchande", "source", "error"]:
            lines.append(f"- {key.capitalize()} : {val}")
    return "\n".join(lines)


# === Test CLI ===
if __name__ == "__main__":
    name = input("Nom du joueur : ")
    info = search_player(name)
    print(format_player_info(info) if info else "Aucun résultat")
