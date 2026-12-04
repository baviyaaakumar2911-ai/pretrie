"""
make_dataset.py - builds data/words.json (run once; you do NOT need to run it again).

Words come from a standard English dictionary file (hunspell en_US.dic).
IMPORTANT: popularity scores are SYNTHETIC (randomly generated, with a fixed
seed so results are repeatable). They are NOT real usage data. Short words get
a boost, because short words are usually used more often in real life.
"""
import json, random, re

random.seed(42)  # same seed -> same scores every time

words = set()
with open("/usr/share/hunspell/en_US.dic", encoding="utf-8", errors="ignore") as f:
    next(f)  # first line is just a count
    for line in f:
        w = line.split("/")[0].strip()          # remove affix flags like "/SM"
        if re.fullmatch(r"[a-z]{2,20}", w):     # lowercase letters only (skips names)
            words.add(w)

rows = []
for w in sorted(words):
    # Log-normal score: most words are rare, a few are very popular.
    base = random.lognormvariate(5, 1.4)
    boost = max(1, 9 - len(w)) * 0.6                 # shorter word -> bigger boost
    rows.append({"word": w, "popularity": max(1, int(base * boost))})

data = {
    "meta": {
        "source": "hunspell en_US dictionary (word list)",
        "popularity_note": "SYNTHETIC sample scores, randomly generated. Not real usage data.",
        "count": len(rows),
    },
    "words": rows,
}
with open("data/words.json", "w") as f:
    json.dump(data, f)
print("Wrote", len(rows), "words")
