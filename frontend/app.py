import streamlit as st
import requests

# ---------- Config ----------
st.set_page_config(page_title="ChampionsBot — Assistant Football", page_icon="🏆", layout="centered")

BACKEND_URL = "http://localhost:8000/query"
BACKEND_STREAM_URL = "http://localhost:8000/query/stream"
BACKEND_NEWS_URL = "http://localhost:8000/news"

# ---------- CSS style UEFA Champions League ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Oswald:wght@400;600;700&family=Montserrat:wght@300;400;500;600;700&display=swap');

/* Fond bleu nuit UCL */
.stApp {
    background: radial-gradient(ellipse at top, #0a1a4f 0%, #050d2b 50%, #02061a 100%);
    color: #ffffff;
    font-family: 'Montserrat', sans-serif;
}

/* Cacher le header Streamlit */
header[data-testid="stHeader"] { display: none; }
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }

/* Largeur du container */
.block-container {
    max-width: 1100px !important;
    padding-top: 2rem !important;
    padding-bottom: 2rem !important;
}

/* HERO */
.hero {
    text-align: center;
    padding: 40px 20px 30px;
    border-bottom: 1px solid rgba(255, 215, 0, 0.15);
    margin-bottom: 30px;
}
.hero-badge {
    display: inline-block;
    padding: 6px 18px;
    background: rgba(0, 200, 83, 0.15);
    border: 1px solid #00c853;
    border-radius: 20px;
    color: #00e676;
    font-size: 12px;
    font-weight: 600;
    letter-spacing: 2px;
    margin-bottom: 20px;
    animation: pulse 2s infinite;
}
@keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.6; }
}
.hero-title {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 72px;
    letter-spacing: 4px;
    margin: 10px 0;
    background: linear-gradient(135deg, #ffd700 0%, #fff 50%, #ffd700 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    text-shadow: 0 0 40px rgba(255, 215, 0, 0.3);
    line-height: 1.1;
}
.hero-subtitle {
    font-family: 'Oswald', sans-serif;
    font-size: 18px;
    letter-spacing: 5px;
    color: #ffd700;
    margin: 10px 0 20px;
    text-transform: uppercase;
}
.hero-desc {
    color: #b8c5e0;
    font-size: 14px;
    max-width: 600px;
    margin: 0 auto;
    line-height: 1.6;
}

/* Section title */
.section-title {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 36px;
    letter-spacing: 3px;
    color: #ffd700;
    text-align: center;
    margin: 40px 0 25px;
    text-transform: uppercase;
}

/* Grille questions recommandées */
div[data-testid="column"] {
    padding: 0 8px !important;
}

/* Boutons questions recommandées */
.stButton > button {
    width: 100%;
    min-height: 56px;
    background: linear-gradient(135deg, rgba(10, 26, 79, 0.8) 0%, rgba(5, 13, 43, 0.9) 100%);
    color: #ffffff;
    border: 1px solid rgba(255, 215, 0, 0.3);
    border-radius: 10px;
    padding: 14px 18px;
    font-family: 'Montserrat', sans-serif;
    font-size: 14px;
    font-weight: 500;
    letter-spacing: 0.3px;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    text-align: center;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
    margin-bottom: 12px;
    white-space: normal;
    line-height: 1.4;
}
.stButton > button:hover {
    background: linear-gradient(135deg, rgba(20, 40, 110, 0.95) 0%, rgba(10, 20, 60, 0.95) 100%);
    border-color: #ffd700;
    transform: translateY(-2px);
    box-shadow: 0 8px 24px rgba(255, 215, 0, 0.2);
}

/* Bouton submit du form — doré */
.stFormSubmitButton > button {
    width: 100%;
    background: linear-gradient(135deg, #ffd700 0%, #ffb700 100%) !important;
    color: #0a1a4f !important;
    border: none !important;
    font-weight: 700 !important;
    letter-spacing: 1px !important;
    text-transform: uppercase !important;
}
.stFormSubmitButton > button:hover {
    background: linear-gradient(135deg, #fff 0%, #ffd700 100%) !important;
    transform: translateY(-2px);
    box-shadow: 0 8px 20px rgba(255, 215, 0, 0.4) !important;
}

/* Input texte du form */
.stTextInput > div > div > input {
    background: rgba(10, 26, 79, 0.6) !important;
    color: #fff !important;
    border: 1px solid rgba(255, 215, 0, 0.3) !important;
    border-radius: 10px !important;
    padding: 14px 18px !important;
    font-family: 'Montserrat', sans-serif !important;
    font-size: 15px !important;
}
.stTextInput > div > div > input:focus {
    border-color: #ffd700 !important;
    box-shadow: 0 0 0 2px rgba(255, 215, 0, 0.2) !important;
}

/* Chat messages */
[data-testid="stChatMessage"] {
    background: rgba(10, 26, 79, 0.5) !important;
    border: 1px solid rgba(255, 215, 0, 0.2);
    border-radius: 12px;
    padding: 16px 20px !important;
    margin: 12px 0 !important;
    backdrop-filter: blur(10px);
}
[data-testid="stChatMessage"] *,
[data-testid="stChatMessage"] p,
[data-testid="stChatMessage"] div,
[data-testid="stChatMessage"] span,
[data-testid="stChatMessage"] li,
[data-testid="stChatMessage"] strong,
[data-testid="stChatMessage"] em {
    color: #ffffff !important;
}
[data-testid="stChatMessage"] code {
    color: #ffd700 !important;
    background: rgba(0, 0, 0, 0.3) !important;
}

/* Footer */
.footer {
    text-align: center;
    padding: 30px 20px;
    color: #7a88b3;
    font-size: 11px;
    letter-spacing: 2px;
    border-top: 1px solid rgba(255, 215, 0, 0.1);
    margin-top: 40px;
}
.footer-accent { color: #ffd700; font-weight: 600; }

/* Cacher la toolbar Streamlit en bas */
[data-testid="stBottomBlockContainer"] { display: none !important; }

/* === CARROUSEL NEWS TWITTER === */
.news-card {
    background: linear-gradient(135deg, rgba(15, 25, 70, 0.95) 0%, rgba(5, 13, 43, 0.95) 100%);
    border: 1px solid rgba(255, 215, 0, 0.35);
    border-radius: 14px;
    padding: 22px 26px;
    min-height: 160px;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.4), 0 0 20px rgba(255, 215, 0, 0.08);
    position: relative;
    margin: 0 4px;
}
.news-card::before {
    content: "𝕏";
    position: absolute;
    top: 14px;
    right: 18px;
    color: rgba(255, 255, 255, 0.85);
    font-size: 22px;
    font-weight: 700;
}
.news-author {
    color: #ffd700;
    font-family: 'Oswald', sans-serif;
    font-weight: 600;
    letter-spacing: 1px;
    font-size: 13px;
    text-transform: uppercase;
    margin-bottom: 8px;
}
.news-title {
    color: #ffffff;
    font-weight: 600;
    font-size: 15px;
    margin-bottom: 8px;
    line-height: 1.35;
}
.news-snippet {
    color: #b8c5e0;
    font-size: 13.5px;
    line-height: 1.55;
    margin-bottom: 10px;
}
.news-meta {
    color: #7a88b3;
    font-size: 11px;
    letter-spacing: 1px;
    text-transform: uppercase;
}
.news-link {
    color: #ffd700 !important;
    text-decoration: none;
    font-weight: 500;
}
.news-link:hover { text-decoration: underline; }

/* Dots indicateur */
.news-dots {
    display: flex;
    justify-content: center;
    gap: 8px;
    margin-top: 14px;
}
.news-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: rgba(255, 215, 0, 0.25);
    transition: all 0.3s;
}
.news-dot.active {
    background: #ffd700;
    width: 22px;
    border-radius: 4px;
    box-shadow: 0 0 8px rgba(255, 215, 0, 0.6);
}

/* Flèches carrousel — on cible les boutons par leur key via parent column */
.carousel-arrow .stButton > button {
    min-height: 160px !important;
    font-size: 28px !important;
    font-weight: 700 !important;
    background: linear-gradient(135deg, rgba(10, 26, 79, 0.6) 0%, rgba(5, 13, 43, 0.6) 100%) !important;
    border: 1px solid rgba(255, 215, 0, 0.2) !important;
    color: #ffd700 !important;
}
.carousel-arrow .stButton > button:hover {
    border-color: #ffd700 !important;
    background: linear-gradient(135deg, rgba(20, 40, 110, 0.95) 0%, rgba(10, 20, 60, 0.95) 100%) !important;
}
</style>
""", unsafe_allow_html=True)

# ---------- HERO ----------
st.markdown("""
<div class="hero">
    <div class="hero-badge">● SYSTÈME EN LIGNE</div>
    <div class="hero-title">🏆 CHAMPIONSBOT ⚽</div>
    <div class="hero-subtitle">★ Assistant Football Intelligent ★</div>
    <div class="hero-desc">Votre expert football propulsé par Claude — stats, classements, matchs, joueurs, tactique. Posez-lui toutes vos questions.</div>
</div>
""", unsafe_allow_html=True)

# ---------- State ----------
if "messages" not in st.session_state:
    st.session_state.messages = []
if "pending_query" not in st.session_state:
    st.session_state.pending_query = None
if "news_idx" not in st.session_state:
    st.session_state.news_idx = 0
if "news_items" not in st.session_state:
    st.session_state.news_items = None

# ---------- Questions recommandées ----------
st.markdown('<div class="section-title">★ Questions Recommandées ★</div>', unsafe_allow_html=True)

recommended_questions = [
    "Donne-moi les statistiques de Mbappé",
    "Quel est le classement actuel de la Ligue 1 ?",
    "Qui a gagné la dernière Ligue des Champions ?",
    "Quand est le prochain match du Real Madrid ?",
    "Qui est le meilleur buteur de la saison ?",
    "Parle-moi des tactiques du Manchester City",
]

# Grille 2 colonnes, remplie ligne par ligne
for i in range(0, len(recommended_questions), 2):
    c1, c2 = st.columns(2, gap="small")
    with c1:
        if st.button(recommended_questions[i], key=f"rec_{i}", use_container_width=True):
            st.session_state.pending_query = recommended_questions[i]
    if i + 1 < len(recommended_questions):
        with c2:
            if st.button(recommended_questions[i + 1], key=f"rec_{i+1}", use_container_width=True):
                st.session_state.pending_query = recommended_questions[i + 1]

# ---------- Carrousel News Twitter/X ----------
st.markdown('<div class="section-title">𝕏 Actu Foot — Breaking News</div>', unsafe_allow_html=True)

# Fetch des news une seule fois par session (cache backend 5 min)
if st.session_state.news_items is None:
    try:
        r = requests.get(BACKEND_NEWS_URL, params={"limit": 8}, timeout=15)
        if r.status_code == 200:
            st.session_state.news_items = r.json().get("items", [])
        else:
            st.session_state.news_items = []
    except Exception:
        st.session_state.news_items = []

news = st.session_state.news_items or []

if not news:
    st.markdown(
        '<div class="news-card"><div class="news-author">@ChampionsBot</div>'
        '<div class="news-title">Pas de news dispo pour le moment</div>'
        '<div class="news-snippet">Le backend n\'a pas renvoyé de news — vérifie que l\'API tourne.</div>'
        '</div>',
        unsafe_allow_html=True,
    )
else:
    idx = st.session_state.news_idx % len(news)
    item = news[idx]

    # Rangée : ← | carte | →
    col_prev, col_card, col_next = st.columns([1, 8, 1], gap="small")

    with col_prev:
        st.markdown('<div class="carousel-arrow">', unsafe_allow_html=True)
        if st.button("‹", key="news_prev", use_container_width=True):
            st.session_state.news_idx = (idx - 1) % len(news)
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    with col_card:
        author = item.get("author", "@X")
        title = item.get("title", "")
        snippet = item.get("snippet", "")
        link = item.get("link", "#")
        date = item.get("date", "")
        st.markdown(f"""
        <div class="news-card">
            <div class="news-author">{author}</div>
            <div class="news-title">{title}</div>
            <div class="news-snippet">{snippet}</div>
            <div class="news-meta">{date} &nbsp;•&nbsp; <a class="news-link" href="{link}" target="_blank">Voir sur X →</a></div>
        </div>
        """, unsafe_allow_html=True)

    with col_next:
        st.markdown('<div class="carousel-arrow">', unsafe_allow_html=True)
        if st.button("›", key="news_next", use_container_width=True):
            st.session_state.news_idx = (idx + 1) % len(news)
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    # Dots indicateur
    dots_html = '<div class="news-dots">'
    for i in range(len(news)):
        cls = "news-dot active" if i == idx else "news-dot"
        dots_html += f'<div class="{cls}"></div>'
    dots_html += '</div>'
    st.markdown(dots_html, unsafe_allow_html=True)

# ---------- Chat ----------
st.markdown('<div class="section-title">💬 Discutez avec ChampionsBot</div>', unsafe_allow_html=True)

# Formulaire intégré (pas fixe en bas)
with st.form(key="chat_form", clear_on_submit=True):
    col_input, col_btn = st.columns([5, 1])
    with col_input:
        user_text = st.text_input(
            "Question",
            placeholder="Posez votre question sur le football...",
            label_visibility="collapsed",
        )
    with col_btn:
        submitted = st.form_submit_button("ENVOYER")

# Récupérer la question (form ou bouton recommandé)
user_input = None
if submitted and user_text.strip():
    user_input = user_text.strip()
elif st.session_state.pending_query:
    user_input = st.session_state.pending_query
    st.session_state.pending_query = None

# Afficher l'historique d'abord (dernier en bas)
for msg in st.session_state.messages:
    with st.chat_message(msg["role"], avatar="⚽" if msg["role"] == "user" else "🤖"):
        st.markdown(msg["content"])

# Traiter la question (avec streaming + mémoire)
if user_input:
    # Historique à envoyer au backend (toutes les messages avant la nouvelle)
    history_payload = [
        {"role": m["role"], "content": m["content"]}
        for m in st.session_state.messages
    ]

    # Ajouter + afficher immédiatement le message utilisateur
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user", avatar="⚽"):
        st.markdown(user_input)

    # Streamer la réponse de l'assistant
    with st.chat_message("assistant", avatar="🤖"):
        placeholder = st.empty()

        def stream_response():
            try:
                with requests.post(
                    BACKEND_STREAM_URL,
                    json={"query": user_input, "match": "", "history": history_payload},
                    stream=True,
                    timeout=180,
                ) as r:
                    if r.status_code != 200:
                        yield f"⚠️ Erreur serveur ({r.status_code})."
                        return
                    for chunk in r.iter_content(chunk_size=None, decode_unicode=True):
                        if chunk:
                            yield chunk
            except requests.exceptions.ConnectionError:
                yield "⚠️ Impossible de contacter le backend (port 8000)."
            except Exception as e:
                yield f"⚠️ Erreur : {e}"

        # st.write_stream consomme le générateur et affiche mot par mot
        full_reply = placeholder.write_stream(stream_response())

    st.session_state.messages.append(
        {"role": "assistant", "content": full_reply if isinstance(full_reply, str) else str(full_reply)}
    )

# ---------- Footer ----------
st.markdown("""
<div class="footer">
    ⚽ <span class="footer-accent">CHAMPIONSBOT</span> • PROPULSÉ PAR CLAUDE (ANTHROPIC) • ★ LE FOOTBALL COMME JAMAIS ★
</div>
""", unsafe_allow_html=True)
