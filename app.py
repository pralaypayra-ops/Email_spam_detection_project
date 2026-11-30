import pickle
import string

import nltk
import pandas as pd
import streamlit as st
from nltk.corpus import stopwords
from nltk.stem.porter import PorterStemmer

st.set_page_config(page_title="Spam Classifier", page_icon="🛡️", layout="centered")

# ---------- Styling ----------
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;600;800&display=swap');

:root {
    --ink: #14213D;
    --muted: #5B6784;
    --accent: #3D5AFE;
    --safe: #0F9D75;
    --safe-bg: #E3F6EF;
    --spam: #D93A44;
    --spam-bg: #FDE8E9;
    --line: #DCE3F0;
}

html, body, [class*="css"], .stApp {
    font-family: 'Manrope', sans-serif;
    color: var(--ink);
}

/* Premium Cybersecurity Background */
.stApp {
    background:
        radial-gradient(ellipse at 10% 10%, rgba(61, 90, 254, 0.13), transparent 40%),
        radial-gradient(ellipse at 90% 85%, rgba(14, 165, 233, 0.12), transparent 40%),
        linear-gradient(135deg, #EAF0FF 0%, #F5F7FF 50%, #E8F4FF 100%);
    background-attachment: fixed;
    min-height: 100vh;
}
/* Main content glass effect */
[data-testid="stMainBlockContainer"] {
    background: rgba(255, 255, 255, 0.55);
    border: 1px solid rgba(255, 255, 255, 0.8);
    border-radius: 24px;
    padding: 30px !important;
    box-shadow: 0 15px 45px rgba(30, 50, 100, 0.07);
}


.hero {
    background: linear-gradient(135deg, #14213D 0%, #2A3E7A 100%);
    border-radius: 20px;
    padding: 28px 32px;
    margin-bottom: 24px;
    color: #FFFFFF;
}
.hero h1 { color: #FFFFFF; font-weight: 800; font-size: 2rem; margin: 0 0 6px 0; padding: 0; }
.hero p { color: #C9D3F0; margin: 0; font-size: 1rem; }

.stTextArea textarea {
    border-radius: 14px;
    border: 2px solid var(--line);
    background: #FFFFFF;
    color: var(--ink);
    font-size: 1rem;
}
.stTextArea textarea:focus { border-color: var(--accent); box-shadow: 0 0 0 3px rgba(61, 90, 254, 0.15); }

.stButton > button {
    border-radius: 12px;
    border: 2px solid var(--line);
    background: #FFFFFF;
    color: var(--ink);
    font-weight: 600;
    transition: border-color 0.15s, color 0.15s;
}
.stButton > button:hover { border-color: var(--accent); color: var(--accent); }
.stButton > button[kind="primary"] {
    background: var(--accent);
    border-color: var(--accent);
    color: #FFFFFF;
    font-weight: 800;
}
.stButton > button[kind="primary"]:hover { background: #2B45D6; color: #FFFFFF; }

.verdict { border-radius: 18px; padding: 22px 26px; margin-top: 18px; border-left: 8px solid; }
.verdict.spam { background: var(--spam-bg); border-color: var(--spam); }
.verdict.safe { background: var(--safe-bg); border-color: var(--safe); }
.verdict h2 { margin: 0 0 4px 0; padding: 0; font-weight: 800; font-size: 1.9rem; }
.verdict.spam h2 { color: var(--spam); }
.verdict.safe h2 { color: var(--safe); }
.verdict p { margin: 0; color: var(--muted); }

.meter { height: 12px; border-radius: 999px; background: #FFFFFF; margin-top: 14px; overflow: hidden; }
.meter > div { height: 100%; border-radius: 999px; }
.meter-label { display: flex; justify-content: space-between; font-size: 0.85rem; color: var(--muted); margin-top: 6px; }

[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid var(--line);
    border-radius: 14px;
    padding: 12px 16px;
}
[data-testid="stSidebar"] { background: #FFFFFF; border-right: 1px solid var(--line); }
#MainMenu, footer { visibility: hidden; }


/* Clean headings */
h1, h2, h3 {
    letter-spacing: -0.7px;
}

/* Smooth card styling */
[data-testid="stMetric"] {
    background: rgba(255, 255, 255, 0.85);
    border: 1px solid #DCE5F5;
    border-radius: 16px;
}

@keyframes gradientBG {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

[data-testid="stSidebar"] {
    background: rgba(255, 255, 255, 0.82);
    backdrop-filter: blur(15px);
    border-right: 1px solid rgba(255,255,255,0.7);
}

.hero {
    position: relative;
    overflow: hidden;
    box-shadow: 0 12px 35px rgba(20, 33, 61, 0.20);
    animation: heroEntry 0.8s ease-out;
}

.hero::before {
    content: "";
    position: absolute;
    width: 220px;
    height: 220px;
    background: rgba(255,255,255,0.09);
    border-radius: 50%;
    top: -100px;
    right: -50px;
    animation: floatCircle 6s ease-in-out infinite;
}

@keyframes heroEntry {
    from {
        opacity: 0;
        transform: translateY(-20px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

@keyframes floatCircle {
    0%, 100% { transform: translateY(0); }
    50% { transform: translateY(25px); }
}

.stButton > button {
    transition: all 0.25s ease !important;
    box-shadow: 0 3px 8px rgba(20,33,61,0.05);
}

.stButton > button:hover {
    transform: translateY(-3px);
    box-shadow: 0 8px 18px rgba(61,90,254,0.18);
}

.stButton > button:active {
    transform: scale(0.96);
}

.verdict {
    animation: resultEntry 0.6s cubic-bezier(.2,.8,.2,1);
    box-shadow: 0 10px 25px rgba(20,33,61,0.08);
    transition: transform 0.3s ease;
}

.verdict:hover {
    transform: translateY(-4px);
}

@keyframes resultEntry {
    from {
        opacity: 0;
        transform: translateY(18px) scale(0.97);
    }
    to {
        opacity: 1;
        transform: translateY(0) scale(1);
    }
}

.meter {
    box-shadow: inset 0 2px 5px rgba(0,0,0,0.08);
}

.meter > div {
    animation: meterFill 1.2s ease-out;
}

@keyframes meterFill {
    from { width: 0; }
}

.stTextArea textarea {
    transition: all 0.3s ease;
    box-shadow: 0 4px 15px rgba(20,33,61,0.03);
}

.stTextArea textarea:focus {
    transform: translateY(-2px);
    box-shadow: 0 8px 22px rgba(61,90,254,0.12);
}

[data-testid="stMetric"] {
    transition: all 0.3s ease;
    box-shadow: 0 5px 15px rgba(20,33,61,0.04);
}

[data-testid="stMetric"]:hover {
    transform: translateY(-5px);
    box-shadow: 0 10px 25px rgba(61,90,254,0.12);
}

[data-testid="stMainBlockContainer"] {
    animation: pageFade 0.8s ease;
}

@keyframes pageFade {
    from { opacity: 0; }
    to { opacity: 1; }
}

</style>
""",
    unsafe_allow_html=True,
)

# ---------- NLP + model loading (cached so they load once) ----------
@st.cache_resource
def load_nlp():
    for pkg, path in [
        ("punkt", "tokenizers/punkt"),
        ("punkt_tab", "tokenizers/punkt_tab"),
        ("stopwords", "corpora/stopwords"),
    ]:
        try:
            nltk.data.find(path)
        except LookupError:
            nltk.download(pkg, quiet=True)
    return PorterStemmer(), set(stopwords.words("english"))


@st.cache_resource
def load_models():
    with open("vectorizer.pkl", "rb") as f:
        tfidf = pickle.load(f)
    with open("model.pkl", "rb") as f:
        model = pickle.load(f)
    return tfidf, model


ps, STOP_WORDS = load_nlp()
try:
    tfidf, model = load_models()
except FileNotFoundError:
    st.error("Could not find `vectorizer.pkl` or `model.pkl`. Put them in the same folder as this app.")
    st.stop()


def transform_text(text):
    tokens = nltk.word_tokenize(text.lower())
    tokens = [t for t in tokens if t.isalnum()]
    tokens = [t for t in tokens if t not in STOP_WORDS and t not in string.punctuation]
    return " ".join(ps.stem(t) for t in tokens)


def spam_probability(vector):
    """Return P(spam) as a float, or None if the model can't give probabilities."""
    if not hasattr(model, "predict_proba"):
        return None
    classes = list(model.classes_)
    if 1 not in classes:
        return None
    return float(model.predict_proba(vector)[0][classes.index(1)])


# ---------- Session state ----------
EXAMPLES = {
    "spam": "WINNER!! You have been selected for a £900 prize reward. Call 09061701461 now to claim. Claim code KL341. Valid 12 hours only.",
    "safe": "Hey, are we still meeting at 6 for dinner? Let me know if you want me to book the table.",
}

st.session_state.setdefault("msg", "")
st.session_state.setdefault("history", [])


def set_example(kind):
    st.session_state.msg = EXAMPLES[kind]


def clear_input():
    st.session_state.msg = ""


# ---------- Sidebar ----------
with st.sidebar:
    st.header("About")
    st.write(
        "Paste an email or SMS and the model tells you whether it looks like spam. "
        "It cleans the text, converts it to TF-IDF features, then classifies it."
    )
    show_clean = st.toggle("Show cleaned text", value=False)
    st.divider()
    total = len(st.session_state.history)
    spam_count = sum(1 for h in st.session_state.history if h["Verdict"] == "Spam")
    st.metric("Messages checked", total)
    st.metric("Flagged as spam", spam_count)
    if total and st.button("Clear history", use_container_width=True):
        st.session_state.history = []
        st.rerun()

# ---------- Main ----------
st.markdown(
    """
<div class="hero">
    <h1>🛡️ Spam Classifier</h1>
    <p>Check any email or SMS in one click.</p>
</div>
""",
    unsafe_allow_html=True,
)

st.text_area(
    "Message",
    key="msg",
    height=170,
    placeholder="Paste the message you want to check...",
)

text = st.session_state.msg
st.caption(f"{len(text)} characters · {len(text.split())} words")

col_predict, col_spam, col_safe, col_clear = st.columns([1.3, 1.2, 1.2, 0.8])
predict_clicked = col_predict.button("Check message", type="primary", use_container_width=True)
col_spam.button("Spam example", on_click=set_example, args=("spam",), use_container_width=True)
col_safe.button("Safe example", on_click=set_example, args=("safe",), use_container_width=True)
col_clear.button("Clear", on_click=clear_input, use_container_width=True)

if predict_clicked:
    if not text.strip():
        st.warning("Enter a message first, then select Check message.")
    else:
        with st.spinner("Checking..."):
            cleaned = transform_text(text)
            vector = tfidf.transform([cleaned])
            is_spam = int(model.predict(vector)[0]) == 1
            p_spam = spam_probability(vector)

        css_class, title = ("spam", "Spam") if is_spam else ("safe", "Not spam")
        detail = (
            "This message shows patterns common in spam. Avoid clicking links or replying."
            if is_spam
            else "This message looks like a normal message."
        )
        st.markdown(
            f'<div class="verdict {css_class}"><h2>{"🚨" if is_spam else "✅"} {title}</h2><p>{detail}</p></div>',
            unsafe_allow_html=True,
        )

        if p_spam is not None:
            color = "#D93A44" if p_spam >= 0.5 else "#0F9D75"
            st.markdown(
                f"""
<div class="meter"><div style="width:{p_spam * 100:.1f}%; background:{color};"></div></div>
<div class="meter-label"><span>Not spam</span><span>Spam probability: {p_spam * 100:.1f}%</span></div>
""",
                unsafe_allow_html=True,
            )

        if show_clean:
            st.caption("Cleaned text sent to the model")
            st.code(cleaned or "(empty after cleaning)", language=None)

        st.session_state.history.insert(
            0,
            {
                "Message": text.strip()[:70] + ("..." if len(text.strip()) > 70 else ""),
                "Verdict": title,
                "Spam probability": f"{p_spam * 100:.1f}%" if p_spam is not None else "n/a",
            },
        )

if st.session_state.history:
    st.subheader("Recent checks")
    st.dataframe(
        pd.DataFrame(st.session_state.history[:10]),
        use_container_width=True,
        hide_index=True,
    )

