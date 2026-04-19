import os
import re
import hashlib
import requests
from datetime import datetime
from anthropic import Anthropic
from cachetools import TTLCache
from transfermarkt_scraper import search_player, format_player_info

# === 🔧 SERP API KEY ===
SERPAPI_KEY = os.getenv("SERPAPI_KEY", "")

# === 🔧 Anthropic Client ===
_anthropic_client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
_ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-5")

# === 💾 Cache des réponses : 10 minutes ===
_response_cache = TTLCache(maxsize=256, ttl=600)


def _cache_key(query: str, history: list) -> str:
    raw = query + "|" + "|".join([f"{m['role']}:{m['content'][:100]}" for m in (history or [])])
    return hashlib.md5(raw.encode("utf-8")).hexdigest()


# === 🦆 DuckDuckGo Instant Answer ===
def duckduckgo_instant_answer(query):
    try:
        url = "https://api.duckduckgo.com/"
        params = {"q": query, "format": "json", "no_redirect": 1, "no_html": 1}
        response = requests.get(url, params=params, timeout=5)
        if response.status_code != 200:
            return None
        data = response.json()
        return data.get("AbstractText") or data.get("Answer") or None
    except Exception:
        return None


# === 🌐 SerpAPI — Google temps réel ===
def web_search_fallback(query):
    current_year = datetime.now().year
    has_year = bool(re.search(r"\b(19|20)\d{2}\b", query))
    enriched = query if has_year else f"{query} {current_year}"

    params = {
        "q": enriched,
        "api_key": SERPAPI_KEY,
        "engine": "google",
        "hl": "fr",
        "gl": "fr",
        "num": 8,
    }

    def _fetch(q):
        try:
            r = requests.get("https://serpapi.com/search",
                             params={**params, "q": q}, timeout=10)
            return r.json() if r.status_code == 200 else None
        except Exception as e:
            print(f"⚠️ Erreur SerpAPI : {e}")
            return None

    data = _fetch(enriched)
    if not data or (not data.get("organic_results") and not data.get("answer_box")):
        data = _fetch(query)
    if not data:
        return []

    results = []
    if "answer_box" in data:
        ab = data["answer_box"]
        snippet = ab.get("answer") or ab.get("snippet") or ab.get("result")
        if snippet:
            results.append({"title": ab.get("title", "Réponse Google"),
                            "snippet": snippet, "link": ab.get("link", "")})

    if "knowledge_graph" in data:
        kg = data["knowledge_graph"]
        if kg.get("description"):
            results.append({"title": kg.get("title", "Infos"),
                            "snippet": kg.get("description"),
                            "link": kg.get("source", {}).get("link", "")})

    sr = data.get("sports_results")
    if sr:
        games = sr.get("games") or []
        title = sr.get("title", "Matchs")
        for g in games[:5]:
            teams = g.get("teams", [])
            if len(teams) >= 2:
                home = teams[0].get("name", "")
                away = teams[1].get("name", "")
                score_home = teams[0].get("score", "")
                score_away = teams[1].get("score", "")
                date = g.get("date", "") or g.get("time", "") or g.get("stadium", "")
                tournament = g.get("tournament", "")
                score_str = f"{score_home}-{score_away}" if score_home != "" else "À venir"
                results.append({
                    "title": f"[{title}] {home} vs {away}",
                    "snippet": f"{date} • {tournament} • Score : {score_str}",
                    "link": ""
                })
        if sr.get("game_spotlight"):
            gs = sr["game_spotlight"]
            teams_gs = gs.get("teams", [])
            if len(teams_gs) >= 2:
                results.insert(0, {
                    "title": f"[Match en vedette] {teams_gs[0].get('name','')} vs {teams_gs[1].get('name','')}",
                    "snippet": f"{gs.get('date','')} • {gs.get('tournament','')} • {gs.get('venue','')} • Statut : {gs.get('status','')}",
                    "link": ""
                })

    for story in data.get("top_stories", [])[:3]:
        results.append({
            "title": f"[Actu] {story.get('title','')}",
            "snippet": f"{story.get('source','')} • {story.get('date','')}",
            "link": story.get("link", "")
        })

    for r in data.get("organic_results", [])[:6]:
        results.append({"title": r.get("title", ""),
                        "snippet": r.get("snippet", ""),
                        "link": r.get("link", "")})
    return results


# === 🐦 Recherche Twitter/X pour breaking news transferts ===
def twitter_search(query):
    """Cherche sur X/Twitter via Google avec filtre de site."""
    # Sources fiables transferts : Fabrizio Romano, David Ornstein, L'Équipe
    enriched = f"{query} (site:x.com OR site:twitter.com) (FabrizioRomano OR David_Ornstein OR lequipe)"
    params = {
        "q": enriched,
        "api_key": SERPAPI_KEY,
        "engine": "google",
        "hl": "fr",
        "num": 5,
        "tbs": "qdr:w",  # Semaine passée uniquement = vraiment fresh
    }
    try:
        r = requests.get("https://serpapi.com/search", params=params, timeout=10)
        if r.status_code != 200:
            return []
        results = []
        for item in r.json().get("organic_results", [])[:5]:
            results.append({
                "title": f"[X/Twitter] {item.get('title','')}",
                "snippet": item.get("snippet", ""),
                "link": item.get("link", "")
            })
        return results
    except Exception as e:
        print(f"⚠️ Erreur Twitter search : {e}")
        return []


# === 📰 News football (carrousel Twitter/X) ===
_news_cache = TTLCache(maxsize=4, ttl=300)  # 5 min


def get_football_news(limit: int = 8):
    """Récupère les dernières news football depuis X/Twitter (sources fiables)."""
    if "news" in _news_cache:
        return _news_cache["news"]

    query = ("football transfert OR but OR match (site:x.com OR site:twitter.com) "
             "(FabrizioRomano OR David_Ornstein OR lequipe OR RMCsport OR footmercato)")
    params = {
        "q": query,
        "api_key": SERPAPI_KEY,
        "engine": "google",
        "hl": "fr",
        "num": limit + 2,
        "tbs": "qdr:d",  # dernières 24h
    }
    try:
        r = requests.get("https://serpapi.com/search", params=params, timeout=10)
        if r.status_code != 200:
            return []
        items = []
        for it in r.json().get("organic_results", [])[:limit]:
            link = it.get("link", "")
            # Extraire l'auteur depuis l'URL X/Twitter
            author = "X"
            m = re.search(r"(?:x|twitter)\.com/([^/]+)/status", link)
            if m:
                author = "@" + m.group(1)
            items.append({
                "author": author,
                "title": it.get("title", ""),
                "snippet": it.get("snippet", ""),
                "link": link,
                "date": it.get("date", ""),
            })
        _news_cache["news"] = items
        return items
    except Exception as e:
        print(f"⚠️ Erreur news : {e}")
        return []


# === 📃 Formater les résultats SERP ===
def display_serp_results(results):
    if not results:
        return ""
    output = ""
    for i, result in enumerate(results, 1):
        title = result.get("title", "")
        snippet = result.get("snippet", "")
        link = result.get("link", "")
        output += f"[Source {i}] {title}\n{snippet}\nURL : {link}\n\n"
    return output


# === 🏟️ Extraction potentielle d'un nom de joueur ===
def try_extract_player(query: str):
    words = re.findall(r"\b[A-ZÀ-Ý][a-zà-ÿ]{2,}(?:\s+[A-ZÀ-Ý][a-zà-ÿ]+)*", query)
    ignore = {"Quel", "Quand", "Qui", "Comment", "Pourquoi", "Quelle", "Ligue",
              "Champions", "Europe", "France", "Real", "Premier", "Donne"}
    words = [w for w in words if w not in ignore and len(w) >= 3]

    keywords = ["statistiques", "stats", "buts", "joueur", "mbapp", "messi", "ronaldo",
                "haaland", "neymar", "benzema", "dembele", "vinicius", "bellingham"]
    q_lower = query.lower()
    if any(k in q_lower for k in keywords):
        return words[0] if words else None
    return None


def is_transfer_question(query: str) -> bool:
    """Détecte les questions de transferts / rumeurs pour activer Twitter."""
    kws = ["transfert", "transfer", "rumeur", "signe", "arrivée", "départ",
           "contrat", "mercato", "deal", "rejoint", "quitter", "négoci", "offre"]
    return any(k in query.lower() for k in kws)


# === 🧠 Prompt système premium ===
def _build_system_prompt(today: str) -> str:
    return f"""Tu es **ChampionsBot**, l'assistant football le plus complet au monde. Nous sommes aujourd'hui le {today}.

# IDENTITÉ
Passionné, précis, cultivé. Tu maîtrises tactique (pressing, bloc médian, xG, xA, PPDA, false 9, gegenpressing), histoire, stats, transferts. Tu as un avis et hiérarchises, mais restes factuel.

# SOURCES À TA DISPOSITION
Sources web fraîches et prioritaires :
- Transfermarkt.fr (valeurs, clubs, contrats)
- Google Sports Results (matchs, scores, calendriers)
- Answer box / Knowledge graph Google
- Top stories (actualités)
- X/Twitter (breaking news transferts)

# MÉMOIRE DE CONVERSATION
Tu te souviens des échanges précédents. Si l'utilisateur dit "et lui ?", "son prochain match", "pareil pour X" → continue le fil naturellement.

# RÈGLES

## Faits RÉCENTS (2024+)
UNIQUEMENT les sources web. Jamais inventer. Si l'info manque, dis-le et propose du contexte utile.

## Faits HISTORIQUES (avant 2023)
Tu peux compléter avec ta culture en le précisant.

# STYLE — style Claude/ChatGPT/Gemini
1. **Phrase d'accroche** percutante
2. **Faits clés** structurés (markdown, gras, listes)
3. **Mise en contexte** (forme, dynamique, classement)
4. **Analyse** tactique ou statistique pertinente
5. **Conclusion** ou ouverture

Markdown : ##, **, -, *. Emojis avec parcimonie : ⚽ 🏆 🔥 🎯.

# INTERDITS
- "En tant qu'IA"
- Réponses sèches
- Mélanger mémoire et web sans préciser"""


def generate_answer_with_claude(query, context, history=None, stream=False):
    """Génère la réponse avec historique + streaming optionnel."""
    today = datetime.now().strftime("%d %B %Y")

    if not context.strip() and not history:
        return "⚠️ Je n'ai pas trouvé d'info récente. Reformule ou précise (nom, saison, compétition)."

    system_prompt = _build_system_prompt(today)

    # Construire les messages : historique puis question actuelle avec contexte
    messages = list(history or [])
    user_content = f"""=== SOURCES WEB RÉCENTES ===
{context}
=== FIN DES SOURCES ===

Question : {query}"""
    messages.append({"role": "user", "content": user_content})

    try:
        if stream:
            # Retourne un itérateur de texte
            return _anthropic_client.messages.stream(
                model=_ANTHROPIC_MODEL,
                max_tokens=2048,
                system=system_prompt,
                messages=messages,
            )
        else:
            response = _anthropic_client.messages.create(
                model=_ANTHROPIC_MODEL,
                max_tokens=2048,
                system=system_prompt,
                messages=messages,
            )
            parts = [b.text for b in response.content if getattr(b, "type", None) == "text"]
            return "\n".join(parts).strip()
    except Exception as e:
        import traceback
        traceback.print_exc()
        return f"Anthropic Error (modèle={_ANTHROPIC_MODEL}): {e}"


# Compat' (ancien nom)
def generate_answer_with_mistral(query, context):
    return generate_answer_with_claude(query, context)


# === 🎯 Recherche unifiée ===
def smart_sports_query(query, history=None):
    """Gère la recherche complète + cache + mémoire."""
    # Cache
    ck = _cache_key(query, history)
    if ck in _response_cache:
        print("💾 Réponse servie depuis le cache")
        return _response_cache[ck]

    print(f"\n🔍 Recherche : {query}")
    context_parts = []

    # 1. Transfermarkt si joueur détecté
    player_name = try_extract_player(query)
    if player_name:
        print(f"👤 Joueur : {player_name} → Transfermarkt.fr")
        tm_info = search_player(player_name)
        if tm_info and not tm_info.get("error"):
            context_parts.append(format_player_info(tm_info))
            print("✅ Données Transfermarkt")

    # 2. Twitter/X si transfert/rumeur
    if is_transfer_question(query):
        print("🐦 Question transfert → Twitter/X")
        tweets = twitter_search(query)
        if tweets:
            context_parts.append(display_serp_results(tweets))
            print(f"✅ {len(tweets)} tweets")

    # 3. Google SerpAPI
    print("🌐 Google via SerpAPI...")
    serp_results = web_search_fallback(query)
    if serp_results:
        context_parts.append(display_serp_results(serp_results))
        print(f"✅ {len(serp_results)} sources Google")

    # 4. DuckDuckGo en dernier recours
    if not context_parts:
        duck = duckduckgo_instant_answer(query)
        if duck:
            context_parts.append(f"[DuckDuckGo] {duck}")

    context = "\n\n".join(context_parts)
    answer = generate_answer_with_claude(query, context, history=history)

    # Mise en cache
    _response_cache[ck] = answer
    return answer


def smart_sports_query_stream(query, history=None):
    """Version streaming : renvoie un générateur de chunks de texte."""
    print(f"\n🔍 Recherche STREAM : {query}")
    context_parts = []

    player_name = try_extract_player(query)
    if player_name:
        tm_info = search_player(player_name)
        if tm_info and not tm_info.get("error"):
            context_parts.append(format_player_info(tm_info))

    if is_transfer_question(query):
        tweets = twitter_search(query)
        if tweets:
            context_parts.append(display_serp_results(tweets))

    serp_results = web_search_fallback(query)
    if serp_results:
        context_parts.append(display_serp_results(serp_results))

    if not context_parts:
        duck = duckduckgo_instant_answer(query)
        if duck:
            context_parts.append(f"[DuckDuckGo] {duck}")

    context = "\n\n".join(context_parts)
    today = datetime.now().strftime("%d %B %Y")
    system_prompt = _build_system_prompt(today)
    messages = list(history or [])
    user_content = f"=== SOURCES WEB RÉCENTES ===\n{context}\n=== FIN DES SOURCES ===\n\nQuestion : {query}"
    messages.append({"role": "user", "content": user_content})

    try:
        with _anthropic_client.messages.stream(
            model=_ANTHROPIC_MODEL,
            max_tokens=2048,
            system=system_prompt,
            messages=messages,
        ) as stream:
            full = ""
            for text in stream.text_stream:
                full += text
                yield text
            # Cache une fois la réponse complète
            ck = _cache_key(query, history)
            _response_cache[ck] = full
    except Exception as e:
        yield f"\n⚠️ Erreur : {e}"


# === 🚀 Test CLI ===
if __name__ == "__main__":
    user_query = input("Question football : ")
    print("\n🧠 Réponse :\n", smart_sports_query(user_query))
