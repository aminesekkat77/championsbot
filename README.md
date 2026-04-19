# 🏆 ChampionsBot — Assistant Football IA

Chatbot football conversationnel au style **UEFA Champions League**, propulsé par **Claude (Anthropic)**.
Il répond en temps réel sur les stats, classements, matchs, joueurs, transferts et tactiques, en s'appuyant sur **SerpAPI**, **DuckDuckGo**, **Transfermarkt.fr** et **X/Twitter** (Fabrizio Romano, David Ornstein, L'Équipe, RMC Sport).

---

## ✨ Fonctionnalités

- 💬 **Chat streaming mot-à-mot** (SSE) — comme ChatGPT / Claude.ai
- 🧠 **Mémoire conversationnelle** — les questions de suivi ("et son adversaire suivant ?") fonctionnent
- ⚡ **Cache TTL 10 min** — économise les crédits API pour les questions répétées
- 🌐 **Recherche web temps réel** — SerpAPI (Google) + DuckDuckGo en fallback
- 👤 **Scraping Transfermarkt.fr** — valeur marchande, club, poste, nationalité, contrat
- 𝕏 **Carrousel News Twitter/X** — breaking news mercato des dernières 24h, avec flèches et dots
- 🎨 **Design UEFA Champions League** — bleu nuit + or, Bebas Neue / Oswald / Montserrat
- ❓ **Questions recommandées** en un clic

---

## 🧰 Stack technique

| Tool / Library     | Rôle                                    |
|--------------------|-----------------------------------------|
| **Claude Sonnet 4.5** | Moteur de génération (Anthropic API) |
| **FastAPI**        | Backend REST + streaming SSE            |
| **Streamlit**      | Frontend avec thème custom UCL          |
| **SerpAPI**        | Google Search + sports_results          |
| **BeautifulSoup**  | Scraping Transfermarkt                  |
| **cachetools**     | Cache TTL réponses & news               |
| **Pydantic**       | Validation des payloads                 |

---

## 🚀 Installation

### 1. Cloner le repo

```bash
git clone https://github.com/<ton-user>/championsbot.git
cd championsbot
```

### 2. Environnement virtuel

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

### 3. Variables d'environnement

Copie `.env.example` en `.env` et renseigne tes clés :

```bash
cp .env.example .env
```

```env
ANTHROPIC_API_KEY=sk-ant-api03-xxxxxxxxxxxxx
ANTHROPIC_MODEL=claude-sonnet-4-5
SERPAPI_KEY=xxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

- **Anthropic** → [console.anthropic.com/settings/keys](https://console.anthropic.com/settings/keys)
- **SerpAPI** → [serpapi.com](https://serpapi.com/) (100 requêtes/mois gratuites)

---

## ▶️ Lancement

**Terminal 1 — Backend API** :
```bash
python -m uvicorn api:app --reload
```
→ disponible sur `http://localhost:8000`

**Terminal 2 — Frontend Streamlit** :
```bash
streamlit run frontend/app.py
```
→ s'ouvre sur `http://localhost:8501`

---

## 📂 Architecture

```
championsbot/
├── api.py                    # FastAPI : /query, /query/stream, /news
├── classifier.py             # Routeur vers agents / web search
├── websearch_agent.py        # SerpAPI + DuckDuckGo + Twitter + cache
├── transfermarkt_scraper.py  # Scraping joueurs Transfermarkt.fr
├── prompts.py                # Prompts système
├── frontend/
│   └── app.py                # UI Streamlit style UCL
├── agents/                   # Agents spécialisés (scores, fixtures, stats)
├── requirements.txt
├── .env.example
└── README.md
```

---

## 🔌 Endpoints API

| Méthode | Route             | Description                               |
|---------|-------------------|-------------------------------------------|
| POST    | `/query`          | Réponse complète (JSON)                   |
| POST    | `/query/stream`   | Réponse streamée mot-à-mot (text/plain)   |
| GET     | `/news?limit=8`   | News X/Twitter pour le carrousel          |

**Payload** `/query` et `/query/stream` :
```json
{
  "query": "Quel est le prochain match du PSG ?",
  "match": "",
  "history": [
    {"role": "user", "content": "..."},
    {"role": "assistant", "content": "..."}
  ]
}
```

---

## 🖼️ Captures d'écran

### 🏠 Page d'accueil — Questions recommandées + Carrousel News X/Twitter
Thème UEFA Champions League (bleu nuit + or), 6 questions en un clic, et carrousel d'actualités mercato depuis X/Twitter avec flèches et dots de navigation.

![Accueil ChampionsBot](assets/home.png)

---

### 💬 Chat streaming — Réponse détaillée style Claude / ChatGPT
Réponse structurée avec titres, emojis, listes à puces. Les mots s'affichent un par un grâce au streaming SSE.

![Chat streaming](assets/chat-stream.png)

---

### 🧠 Mémoire conversationnelle — Questions de suivi
"Comparaison avec Vinicius s'il te plaît" → le bot comprend qu'on parle toujours de Mbappé et produit un duel comparatif complet.

![Mémoire conversationnelle](assets/memory-followup.png)

---

## 📝 Licence

Projet personnel à but éducatif. Les données Transfermarkt et X/Twitter restent la propriété de leurs éditeurs respectifs.

---

## 👤 Auteur

**Amine Sekkat** — [GitHub](https://github.com/aminesekkat77)
