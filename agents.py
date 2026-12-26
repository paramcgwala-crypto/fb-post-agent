import streamlit as st
import requests, json
import xml.etree.ElementTree as ET


# ---------- Common: Gemini se baat ----------
def ai(q):
    u = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent"
    d = {"contents": [{"parts": [{"text": q}]}],
         "generationConfig": {"responseMimeType": "application/json"}}   # jawab JSON mein
    r = requests.post(u, json=d, headers={"x-goog-api-key": st.session_state["KEY"]}, timeout=120)
    r.raise_for_status()
    return json.loads(r.json()["candidates"][0]["content"]["parts"][0]["text"])


# ---------- Agent 1: Trend ----------
def trend_agent(top):
    r = requests.get("https://trends.google.com/trending/rss?geo=IN", timeout=30)
    x = ET.fromstring(r.content)
    t = [i.find("title").text for i in x.iter("item")]            # India ke trends
    return ai(f"""Inme se sirf wo trends chuno jo "{top}" se sach mein jude hain: {t}.
JSON list do. Koi na juda ho to khali list [] do.""")


# ---------- Agent 2: Planner ----------
def plan_agent(top, n, t, old):
    return ai(f"""Topic "{top}" ke liye {n} alag post ideas do.
Tip, sawaal, common galti, mini guide, fact jaise alag type rakho.
Kaam ke trends: {t}. Ye pehle ban chuke, dobara mat do: {old}. JSON list of strings do.""")


# ---------- Agent 3: Writer ----------
def write_agent(p):
    return ai(f"""In ideas par Facebook posts likho, Hinglish mein: {p}
JSON list do. Har item: t (chhota title), p (card ke liye 2 line tip),
c (description), i (English mein photo ka prompt jo topic aur post se juda ho,
realistic ya clean illustration, photo mein koi text nahi). t aur p mein emoji mat daalo.""")


# ---------- Agent 4: Checker ----------
def check_agent(d):
    return ai(f"""Tum editor ho. In posts ko check karo: {d}
Galat fact theek karo, clickbait aur politics hatao, description behtar karo.
Same JSON format (t, p, c, i) mein list wapas do.""")


# ---------- Agent 5: Caption aur Hashtag ----------
def tag_agent(d, t):
    return ai(f"""Har post ka c (caption) aur h (hashtags) theek karo.
c: 2-3 line, post ke topic se juda, pehli line hook, aakhir mein ek sawaal.
h: sirf 5 hashtags ek string mein. 3 post ke exact topic ke, 2 us field ke popular.
Aaj ke trends: {t}. Trend tabhi use karo jab post se sach mein juda ho.
Posts: {d}
JSON list do, har item mein t, p, c, i, h.""")   # t, p, i mat badlo
