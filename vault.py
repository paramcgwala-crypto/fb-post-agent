import streamlit as st
import os, json, base64, hashlib
from cryptography.fernet import Fernet

FILE = "keys.enc"                                   # lock ki hui keys yahan
NAMES = ["KEY", "ACC", "CFT", "NUM"]
NAMES += [f"{a}{i}" for i in range(1, 6) for a in ("NAME", "PID", "TOK")]   # 5 page tak


def lock(pw, salt):                                 # password se taala banao
    k = hashlib.pbkdf2_hmac("sha256", pw.encode(), salt, 600000)
    return Fernet(base64.urlsafe_b64encode(k))


def save():
    pw = st.session_state["PW"]
    if len(pw) < 8:
        st.session_state["msg"] = "Password kam se kam 8 akshar ka rakho"
        return
    salt = os.urandom(16)
    d = {n: st.session_state[n] for n in NAMES if n in st.session_state}
    with open(FILE, "wb") as f:
        f.write(salt + lock(pw, salt).encrypt(json.dumps(d).encode()))
    st.session_state["msg"] = "Keys save ho gayi"


def load():
    try:
        with open(FILE, "rb") as f:
            x = f.read()
        d = json.loads(lock(st.session_state["PW"], x[:16]).decrypt(x[16:]))
        for n in d:
            st.session_state[n] = d[n]              # box apne aap bhar jayenge
        st.session_state["msg"] = "Keys load ho gayi"
    except Exception:
        st.session_state["msg"] = "Password galat hai ya keys save nahi hain"


def keys_box():
    s = st.sidebar
    s.header("Apni keys")
    s.text_input("Gemini key", type="password", key="KEY")
    s.text_input("Cloudflare Account ID", key="ACC")
    s.text_input("Cloudflare token", type="password", key="CFT")
    num = s.number_input("Kitne page", 1, 5, key="NUM")
    pages = []
    for i in range(1, num + 1):
        e = s.expander(f"Page {i}", expanded=(i == 1))
        e.text_input("Page ka naam", key=f"NAME{i}")
        e.text_input("Page ID", key=f"PID{i}")
        e.text_input("Page token", type="password", key=f"TOK{i}")
        pages.append((st.session_state[f"NAME{i}"] or f"Page {i}",
                      st.session_state[f"PID{i}"], st.session_state[f"TOK{i}"]))
    s.text_input("Save password", type="password", key="PW")
    s.button("Keys save karo", on_click=save)
    s.button("Keys load karo", on_click=load)
    if "msg" in st.session_state:
        s.info(st.session_state.pop("msg"))
    return pages
