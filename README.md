# FB Post Agent

Topic do, AI Facebook posts (caption aur photo) banakar aapke pages par schedule karta hai.

**Live App:** https://fb-post-agent.streamlit.app/

## Chalana

```
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Keys

Gemini key, Cloudflare Account ID aur token, Page ID aur token app ke left side mein daalo. "Keys save karo" dabane par ye password se lock hokar `keys.enc` mein save hote hain.

## Free deploy

GitHub par `app.py`, `agents.py`, `vault.py`, `history.py`, `requirements.txt`, `.gitignore` daalo, phir share.streamlit.io par app banao.
