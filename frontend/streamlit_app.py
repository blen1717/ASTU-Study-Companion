import uuid
import pandas as pd
import requests
import streamlit as st
from datetime import date, timedelta

API_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="ASTU Study Companion", page_icon="🎓", layout="centered")

# ---------- custom look ----------
st.markdown(
    """
    <style>
    .hero {background: linear-gradient(135deg, #0F766E, #134E4A); color: white;
           padding: 1.4rem 1.6rem; border-radius: 16px; margin-bottom: 1rem;}
    .hero h1 {color: white; margin: 0; font-size: 1.9rem;}
    .hero p {margin: .3rem 0 0 0; opacity: .9;}
    div[data-testid="stChatMessage"] {border-radius: 14px;}
    .stButton > button {border-radius: 10px;}
    </style>
    <div class="hero">
      <h1>🎓 ASTU Study Companion</h1>
      <p>Your probability tutor for Math3211: ask, calculate, practice, and explore.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
if "messages" not in st.session_state:
    st.session_state.messages = []

EXAMPLES = {
    "📝 Quiz me": "Make me a 5-question quiz on the main topic in my notes.",
    "🎲 Binomial example": "A fair coin is tossed 10 times. What is the probability of exactly 3 heads?",
    "📈 Normal example": "Scores are normal with mean 50 and std 10. What is the probability a student scores above 60?",
}


@st.cache_data(show_spinner=False)
def fetch_file(filename: str):
    r = requests.get(f"{API_URL}/files/{filename}", timeout=30)
    return r.content if r.status_code == 200 else None


def group_pages(sources):
    by_file = {}
    for s in sources:
        by_file.setdefault(s["file"], [])
        if s.get("page") and str(s["page"]).isdigit():
            by_file[s["file"]].append(int(s["page"]))
    result = {}
    for file, pages in by_file.items():
        pages = sorted(set(pages))
        ranges, i = [], 0
        while i < len(pages):
            j = i
            while j + 1 < len(pages) and pages[j + 1] == pages[j] + 1:
                j += 1
            ranges.append(str(pages[i]) if i == j else f"{pages[i]}-{pages[j]}")
            i = j + 1
        result[file] = ", ".join(ranges)
    return result


def show_extras(msg, idx):
    if msg.get("tools_used"):
        st.caption("🔧 Tools used: " + ", ".join(msg["tools_used"]))
    grouped = group_pages(msg.get("sources", []))
    if grouped:
        with st.expander("📚 Sources and pages"):
            for file, pages in grouped.items():
                st.write(f"📄 **{file}**" + (f" — pages {pages}" if pages else ""))
                data = fetch_file(file)
                if data:
                    st.download_button(f"Download {file}", data=data,
                                       file_name=file, key=f"dl_{idx}_{file}")


def chat_as_markdown():
    lines = ["# ASTU Study Companion — my study notes", ""]
    for m in st.session_state.messages:
        who = "**Me:**" if m["role"] == "user" else "**Companion:**"
        lines += [f"{who} {m['content']}", ""]
    return "\n".join(lines)


# ---------- sidebar ----------
clicked = None
with st.sidebar:
    page = st.radio("Mode", ["💬 Tutor", "🎲 Probability Lab"], key="page")
    st.divider()

    if page == "💬 Tutor":
        st.subheader("Quick actions")
        for label, text in EXAMPLES.items():
            if st.button(label, use_container_width=True):
                clicked = text
        with st.expander("📅 Exam planner"):
            exam_date = st.date_input(
                "Exam date",
                value=date.today() + timedelta(days=14),
                min_value=date.today(),
            )
            covers = st.text_input("What does it cover? (optional)",
                                   placeholder="e.g. Chapters 2 and 3")
            if st.button("Make my study plan", use_container_width=True):
                clicked = (
                    f"My exam is on {exam_date.isoformat()}. "
                    + (f"It covers: {covers}. " if covers else "")
                    + "How many days are left? Make me a realistic study plan "
                      "(day by day if it is under 14 days away, otherwise week by week)."
                )
        st.divider()

        msgs = st.session_state.messages
        questions = sum(1 for m in msgs if m["role"] == "user")
        tool_calls = sum(len(m.get("tools_used", [])) for m in msgs if m["role"] == "assistant")
        c1, c2 = st.columns(2)
        c1.metric("Questions", questions)
        c2.metric("Tool calls", tool_calls)

        st.download_button(
            "⬇️ Download chat as notes", data=chat_as_markdown(),
            file_name="study_notes.md", mime="text/markdown",
            use_container_width=True, disabled=not msgs,
        )
        if st.button("🗑️ New chat", use_container_width=True):
            st.session_state.messages = []
            st.session_state.session_id = str(uuid.uuid4())
            st.rerun()

    st.caption("Built by Blen · ASTU AI Bootcamp")


# ---------- Probability Lab page ----------
def lab_page():
    st.subheader("🎲 Probability Lab")
    st.caption("Move the sliders and watch the distribution change.")
    dist = st.selectbox("Distribution", ["binomial", "poisson", "normal"])
    b = 0.0
    if dist == "binomial":
        a = st.slider("n (number of trials)", 1, 100, 10)
        b = st.slider("p (success probability)", 0.0, 1.0, 0.5, 0.01)
    elif dist == "poisson":
        a = st.slider("λ (average rate)", 0.5, 30.0, 4.0, 0.5)
    else:
        a = st.slider("mean", -50.0, 100.0, 50.0, 1.0)
        b = st.slider("standard deviation", 1.0, 30.0, 10.0, 1.0)

    try:
        r = requests.get(f"{API_URL}/lab", params={"dist": dist, "a": a, "b": b}, timeout=30)
        r.raise_for_status()
        data = r.json()
    except Exception as e:
        st.error(f"Could not reach the backend: {e}")
        return

    df = pd.DataFrame({"x": data["x"], "probability": data["y"]}).set_index("x")
    if dist == "normal":
        st.line_chart(df)
    else:
        st.bar_chart(df)
    st.info(data["summary"])


if page == "🎲 Probability Lab":
    lab_page()
    st.stop()

# ---------- Tutor page ----------
if not st.session_state.messages:
    st.markdown("#### What would you like to do?")
    cols = st.columns(3)
    cards = [
        ("💡 Understand a concept", "Explain the main idea of Chapter 2 in simple words."),
        ("🧮 Solve a problem", "A fair coin is tossed 10 times. What is the probability of exactly 3 heads?"),
        ("📝 Test myself", "Make me a 5-question quiz on the main topic in my notes."),
    ]
    for col, (label, text) in zip(cols, cards):
        if col.button(label, use_container_width=True):
            clicked = text

for i, m in enumerate(st.session_state.messages):
    with st.chat_message(m["role"]):
        st.markdown(m["content"])
        if m["role"] == "assistant":
            show_extras(m, i)

prompt = st.chat_input("Ask about your lecture notes, or give me a problem to solve...") or clicked

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                r = requests.post(
                    f"{API_URL}/chat",
                    json={"message": prompt, "session_id": st.session_state.session_id},
                    timeout=180,
                )
                r.raise_for_status()
                data = r.json()
                msg = {"role": "assistant", "content": data["answer"],
                       "sources": data.get("sources", []),
                       "tools_used": data.get("tools_used", [])}
            except Exception as e:
                msg = {"role": "assistant", "content": f"Could not reach the backend: {e}",
                       "sources": [], "tools_used": []}
        st.markdown(msg["content"])
        show_extras(msg, len(st.session_state.messages))
    st.session_state.messages.append(msg)
    st.rerun()