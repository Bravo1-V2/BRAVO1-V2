import streamlit as st, os, requests
import google.generativeai as genai

st.set_page_config(page_title="BRAVO1 V2", page_icon="🔥")
st.title("🔥 BRAVO1 V2 - Live Search")
st.caption("PNG Assistant | Live: Tavily + Brave + DuckDuckGo")

GEMINI_KEY = os.environ.get("GEMINI_KEY")
TAVILY_KEY = os.environ.get("TAVILY_KEY")
BRAVE_KEY = os.environ.get("BRAVE_KEY")
genai.configure(api_key=GEMINI_KEY)
model = genai.GenerativeModel("gemini-2.5-flash")

def s_tavily(q):
    try:
        r = requests.post("https://api.tavily.com/search", json={"api_key": TAVILY_KEY, "query": q, "max_results": 3}, timeout=10)
        if r.status_code == 200:
            return "\n".join([x['content'][:600] for x in r.json().get('results', [])]), "Tavily"
    except: pass
    return None, None

def s_brave(q):
    try:
        r = requests.get("https://api.search.brave.com/res/v1/web/search", headers={"X-Subscription-Token": BRAVE_KEY}, params={"q": q, "count": 3}, timeout=10)
        if r.status_code == 200:
            return "\n".join([x.get('description','') for x in r.json().get('web', {}).get('results', [])]), "Brave"
    except: pass
    return None, None

def s_ddg(q):
    try:
        from duckduckgo_search import DDGS
        with DDGS() as ddgs:
            res = list(ddgs.text(q, max_results=3))
            return "\n".join([x.get('body','') for x in res]), "DuckDuckGo"
    except: pass
    return None, None

def search(q):
    for f in [s_tavily, s_brave, s_ddg]:
        res, src = f(q)
        if res: return res, src
    return "No live results", "Knowledge"

if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "assistant", "content": "Hello, I am BRAVO1 V2. I can now search live internet for PNG prices. How can I assist?"}]

for m in st.session_state.messages:
    with st.chat_message(m["role"]): st.write(m["content"])

live = st.toggle("🌐 Live Search", value=True)

if p := st.chat_input("Ask BRAVO1 V2..."):
    st.session_state.messages.append({"role": "user", "content": p})
    with st.chat_message("user"): st.write(p)
    with st.chat_message("assistant"):
        with st.spinner("Searching live..."):
            if live:
                info, src = search(p)
                prompt = f"You are BRAVO1, PNG assistant. Live info from {src}: {info}. Question: {p}. Answer in Kina (K), mention PNG shops: Brian Bell, Courts PNG, Vision City. Simple English, bullet points."
            else:
                src = "Knowledge"
                prompt = f"You are BRAVO1, PNG assistant. Question: {p}. Answer in Kina, PNG shops."
            ans = model.generate_content(prompt).text
            st.write(ans)
            st.caption(f"Source: {src}")
            st.session_state.messages.append({"role": "assistant", "content": ans})
