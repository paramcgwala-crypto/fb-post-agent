import streamlit as st
import requests, io, textwrap, base64
from datetime import datetime, date, time, timedelta
from zoneinfo import ZoneInfo
from PIL import Image, ImageDraw, ImageFont
from vault import keys_box
import history
from agents import trend_agent, plan_agent, write_agent, check_agent, tag_agent

st.title("FB Post Agent")

pages = keys_box()
acc = st.session_state["ACC"]
cft = st.session_state["CFT"]
ist = ZoneInfo("Asia/Kolkata")             # India ka time


# ---------- Image agent ----------
@st.cache_data(show_spinner="Photo ban rahi hai...")              # same photo dobara nahi banegi
def photo(q, acc, cft):
    u = f"https://api.cloudflare.com/client/v4/accounts/{acc}/ai/run/@cf/black-forest-labs/flux-1-schnell"
    r = requests.post(u, headers={"Authorization": f"Bearer {cft}"}, json={"prompt": q, "steps": 4}, timeout=120)
    r.raise_for_status()
    return base64.b64decode(r.json()["result"]["image"])


def card(t, p, q):
    im = Image.new("RGBA", (1080, 1080), "#12355B")               # keys na ho to neela card
    if acc and cft:
        try:
            ph = Image.open(io.BytesIO(photo(q, acc, cft)))       # AI photo
            im = ph.convert("RGBA").resize((1080, 1080))
        except Exception as e:
            st.warning(f"AI photo nahi bani: {e}")
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).rectangle((0, 660, 1080, 1080), fill=(0, 0, 0, 180))   # text ke peeche patti
    im = Image.alpha_composite(im, lay)
    d = ImageDraw.Draw(im)
    f1 = ImageFont.load_default(size=56)                          # title font
    f2 = ImageFont.load_default(size=36)                          # tip font
    d.multiline_text((50, 690), textwrap.fill(t, 32), font=f1, fill="#FFD166", spacing=10)
    d.multiline_text((50, 850), textwrap.fill(p, 52), font=f2, fill="white", spacing=10)
    b = io.BytesIO()
    im.convert("RGB").save(b, "PNG")
    return b.getvalue()


# ---------- Input ----------
top = st.text_input("Topic", "Python tips")
sel = st.multiselect("Kis page par post karna hai", range(len(pages)), default=[0],
                     format_func=lambda i: pages[i][0])
ok = bool(sel) and all(pages[i][1] and pages[i][2] for i in sel)    # ID aur token bhare hain
n = st.slider("Din mein kitni photo", 1, 12, 12)
days = st.slider("Kitne din ka schedule", 1, 7, 7)
day = st.date_input("Kis din se", date.today() + timedelta(days=1))
vcap = st.text_area("Video ka caption")
vid = st.file_uploader("Video (max 2, sirf pehle din)", type=["mp4"], accept_multiple_files=True)
hrs = range(8, 8 + n)                               # 1 ghante ka gap


def ts(d, h):                                       # din aur ghante ka timestamp
    return int(datetime.combine(d, time(h), ist).timestamp())


# ---------- Saare agents ek saath ----------
def make():
    if not st.session_state["KEY"]:
        st.error("Pehle left side mein Gemini key daalo")
        st.stop()
    try:
        with st.status("Agents kaam kar rahe hain..."):
            st.write("Trend agent")
            t = trend_agent(top)
            st.write("Planner agent")
            p = plan_agent(top, n, t, history.read()["titles"][-90:])
            st.write("Writer agent")
            d = write_agent(p)
            st.write("Checker agent")
            d = check_agent(d)
            st.write("Caption agent")
            return tag_agent(d, t)
    except Exception as e:
        code = getattr(getattr(e, "response", None), "status_code", "")
        if code == 429:
            st.error("Gemini ki free limit khatam. Jo schedule ho gaya wo safe hai, kal baaki karo.")
        else:
            st.error(f"Posts nahi bani ({type(e).__name__} {code}). Gemini key aur internet check karo.")
        st.stop()


# ---------- Poster agent ----------
def send(df, dt, vids):
    job = []
    for x, h in zip(df, hrs):
        job.append(("photos", h, {"caption": x["c"] + "\n\n" + x["h"]}, card(x["t"], x["p"], x["i"]), x["t"]))
    for v, h in zip(vids, (20, 21)):                # video: 8 aur 9 baje
        job.append(("videos", h, {"description": vcap}, v.getvalue(), ""))
    now = datetime.now(ist).timestamp()
    for i in sel:
        name, pid, tok = pages[i]
        for kind, h, d, file, title in job:
            slot = f"{pid}-{ts(dt, h)}"
            if slot in history.read()["done"] or ts(dt, h) < now + 900:
                continue                            # pehle se hai ya time nikal gaya
            x = dict(d, published="false", scheduled_publish_time=ts(dt, h), access_token=tok)
            r = requests.post(f"https://graph.facebook.com/v26.0/{pid}/{kind}", data=x,
                              files={"source": file}, timeout=300)
            if not r.ok:
                st.error(f"{name}: {r.json()}")     # error aaya to ruk jao
                st.stop()
            history.add(title, slot)
            st.success(f"{name}: {dt} {h}:00 schedule ho gaya")


def full(dt):                                       # kya ye din pehle se bhara hai
    done = history.read()["done"]
    return all(f"{pages[i][1]}-{ts(dt, h)}" in done for i in sel for h in hrs)


# ---------- Buttons ----------
auto = st.button("Banao aur schedule karo", type="primary")
show = st.button("Sirf preview dekho (1 din)")

if auto:
    if not ok:
        st.error("Page chuno aur uska ID aur token daalo")
        st.stop()
    st.session_state.pop("d", None)
    for k in range(days):
        dt = day + timedelta(days=k)
        if full(dt) and not (vid and k == 0):
            st.info(f"{dt} pehle se schedule hai")  # limit bachao
            continue
        send(make(), dt, vid if k == 0 else [])
    st.success("Kaam ho gaya")

if show:
    st.session_state.pop("d", None)
    st.session_state["d"] = make()

if "d" not in st.session_state:
    st.stop()

df = st.data_editor(st.session_state["d"])
for x in df:
    st.image(card(x["t"], x["p"], x["i"]), width=300)

if st.button("Sab schedule karo"):
    if not ok:
        st.error("Page chuno aur uska ID aur token daalo")
        st.stop()
    send(df, day, vid)
    del st.session_state["d"]
