"""
tests.py - quick automatic checks. Run with:  python3 tests.py
Each 'assert' stops the program with an error if the condition is False.
"""
from trie import Trie
from analytics import linear_search, compare

# A tiny hand-made dataset so we can predict the answers.
SMALL = [("car", 50), ("card", 90), ("care", 70), ("cat", 10), ("dog", 99)]

def build(pairs):
    t = Trie()
    for w, p in pairs:
        t.insert(w, p)
    return t

t = build(SMALL)

# 1. Insertion counts
assert t.word_count == 5
# nodes: root; c,a,r,d,e (car/card/care share c-a-r); t (cat); d,o,g  => 1+5+1+3 = 10 (shared letters are stored once)
assert t.node_count == 10

# 2. Popularity ranking: highest first
words = [w["word"] for w in t.autocomplete("car")[0]]
assert words == ["card", "care", "car"], words

# 3. Limit is respected
assert len(t.autocomplete("c", limit=2)[0]) == 2

# 4. No match and empty-ish cases
assert t.autocomplete("xyz")[0] == []
assert t.autocomplete("cars")[0] == []          # prefix longer than any word

# 5. A prefix that is itself a word is included
assert "car" in [w["word"] for w in t.autocomplete("car")[0]]

# 6. Trie and Linear Search must give identical answers
for prefix in ["c", "ca", "car", "d", "z", "dog"]:
    assert t.autocomplete(prefix, 10)[0] == linear_search(SMALL, prefix, 10)[0], prefix

# 7. Linear search really checks every word
assert linear_search(SMALL, "car")[1]["words_checked"] == 5

# 8. Compare function agrees on the real dataset too
import json
data = json.load(open("data/words.json"))["words"]
big = build([(r["word"], r["popularity"]) for r in data])
pairs = [(r["word"], r["popularity"]) for r in data]
for prefix in ["a", "pre", "inter", "qu", "zzz"]:
    assert compare(big, pairs, prefix, runs=2)["same_results"], prefix

print("All tests passed.")
