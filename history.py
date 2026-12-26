import json

FILE = "history.json"                       # purani posts ka record


def read():
    try:
        with open(FILE, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"titles": [], "done": []}   # pehli baar khali


def add(title, slot):
    h = read()
    h["done"].append(slot)                  # ye page + time bhar gaya
    if title and title not in h["titles"]:
        h["titles"].append(title)
    with open(FILE, "w", encoding="utf-8") as f:
        json.dump(h, f)
