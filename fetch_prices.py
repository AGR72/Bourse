import json
import sys
from datetime import datetime, timezone

import pandas as pd
import yfinance as yf

# Lit la liste des titres (un symbole par ligne, sans le suffixe .SW)
with open("tickers.txt", encoding="utf-8") as f:
    syms = [l.strip() for l in f if l.strip() and not l.startswith("#")]
tick = [s + ".SW" for s in syms]

df = yf.download(tick, period="1y", interval="1d", group_by="ticker",
                 auto_adjust=False, progress=False, threads=True)
df = df.dropna(how="all")
dates = [d.strftime("%Y-%m-%d") for d in df.index]

out = []
for s, t in zip(syms, tick):
    try:
        full = df[t]["Close"]
        c = full.dropna()
        if len(c) < 2:
            continue
        p = float(c.iloc[-1])

        def ch(n):
            return round((p / float(c.iloc[-1 - n]) - 1) * 100, 2) if len(c) > n else None

        out.append({
            "s": s,
            "p": round(p, 2),
            "d": ch(1),    # jour
            "w": ch(5),    # semaine (5 séances)
            "m": ch(21),   # mois (21 séances)
            "y": round((p / float(c.iloc[0]) - 1) * 100, 2) if len(c) > 200 else None,
            # historique : dernier cours de chaque jour, aligné sur "dates"
            "h": [None if pd.isna(v) else round(float(v), 2) for v in full.ffill()],
        })
    except Exception:
        continue  # symbole inconnu ou sans données : on l'ignore

if not out:
    sys.exit("Aucune donnée récupérée, data.json conservé tel quel.")

with open("data.json", "w", encoding="utf-8") as f:
    json.dump({"updated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
               "dates": dates, "stocks": out}, f, ensure_ascii=False, separators=(",", ":"))
print(len(out), "titres enregistrés")
