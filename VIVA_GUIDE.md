# PRETRIE - Viva Preparation Guide

## 1. What is a Trie?
A tree where every node is ONE letter. Following a path from the top (the root) spells a prefix.
Words that share a beginning share the same path.

    root
     |- c - a - r*  - d*        (car, card, care)
     |        |    \- e*
     |        \- t*             (cat)
     \- d - o - g*              (dog)      * = a word ends here

Say it as: "A Trie stores words letter by letter, so words with the same beginning share the same nodes.
That is why searching by prefix is fast."

## 2. Why a Trie for autocomplete?
Autocomplete is always a PREFIX question ("what starts with car?"). A Trie answers it by walking only
len(prefix) steps, then reading just the words below that spot. A list has to look at every word.

## 3. How insertion works (trie.py -> insert)
Insert "cat":
1. Start at the root.
2. Is there a child "c"? No -> create it. Move into it.
3. Is there a child "a"? No -> create it. Move into it.
4. Is there a child "t"? No -> create it. Move into it.
5. Mark this node `is_word = True` and store the popularity.
Inserting "car" later REUSES c and a, and only creates "r". Shared letters are stored once
(our 61,917 words need 194,655 nodes, far fewer than the total letters).

## 4. How prefix searching works (find_prefix + autocomplete)
Search "ca":
1. Walk root -> c -> a. If any letter has no child, stop: there are no matches (fast "no").
2. From the node "a", do a depth-first search: visit every node below it, collect nodes where `is_word` is True.
3. Sort the collected words by popularity (highest first), return the top N.
`self.children` is a dictionary, so "does this letter exist?" is one quick lookup.

## 5. What is Linear Search? (analytics.py -> linear_search)
Check every word, one by one: "does it start with the prefix?" Simple and correct, but the work grows
with the dataset: 61,917 words = 61,917 checks, every single time, even for a prefix like "zzzq".

## 6. Time complexity
Let N = number of words, L = prefix length, M = number of matching words, K = average word length.
- Linear Search: O(N x L) in the worst case (every word checked, up to L letters each) + sorting matches.
- Trie prefix walk: O(L) - it does NOT depend on N.
- Trie collecting matches: proportional to the nodes below the prefix (about M x K at most).
- Sorting matches (both methods): O(M log M).
- Insertion: O(word length) per word. Memory: more than a plain list (each node is an object).
Honest summary: the Trie wins when the prefix is long or specific (few matches). For a one-letter prefix
with thousands of matches, both methods do a lot of work and the gap shrinks (you can see this in the Lab).

## 7. How popularity ranking works
Each word's end node stores a popularity number. After collecting the matches we sort by
`(-popularity, word)`: biggest score first, alphabetical for ties. The scores in this project are
SYNTHETIC (random, fixed seed), because no real usage data was available. Say this openly in the viva.

## 8. How Flask connects frontend and backend
- Flask is a small Python web server. `@app.route("/api/suggest")` says: "when the browser asks for this URL, run this function".
- script.js calls `fetch("/api/suggest?prefix=car")`. Flask reads `prefix`, asks the Trie, and returns JSON using `jsonify`.
- script.js receives the JSON and builds the list on the page.
- `/` returns index.html through `render_template`. `url_for('static', ...)` finds the CSS and JS files.
Flow: you type -> script.js -> Flask route -> Trie -> JSON -> script.js -> page updates.

API endpoints: `/api/info` (dataset), `/api/suggest` (autocomplete), `/api/explore` (Trie Explorer), `/api/compare` (Lab).

## 9. What each file does
| File | Job |
|------|-----|
| app.py | Starts Flask, loads words.json into the Trie, defines the routes, handles errors |
| trie.py | TrieNode and Trie classes: insert, find_prefix, autocomplete, explore |
| analytics.py | linear_search and compare (counts + averaged timing) |
| templates/index.html | Page structure (search bar, panels, explorer, lab) |
| static/style.css | Look and feel: colours, layout, animations, mobile layout |
| static/script.js | Sends requests to Flask, draws suggestions, explorer and lab results |
| data/words.json | 61,917 words with synthetic popularity + a meta section describing the data |
| make_dataset.py | One-off script that created words.json |
| tests.py | Automatic checks (ranking, no-match, Trie == Linear results) |

## 10. How the comparison stays honest
- Trie metric: NODES VISITED. Linear metric: WORDS CHECKED and LETTERS COMPARED. They are different operations,
  so the page never claims "X nodes = X comparisons".
- Real time is measured with `time.perf_counter()`, 20 runs averaged. Nothing is hardcoded.
- Both methods include sorting, and `same_results` proves they return identical answers.
- Timing varies per machine and per run; the counts do not.

## 11. Questions the examiner may ask
- "Why not just use a dictionary/set?" A hash set answers "is this exact word present?", not "what starts with ca?".
- "Why not a sorted list + binary search?" That also works for prefixes (O(log N) to find the start), and is more memory efficient. A Trie's advantages: walking letter by letter lets us show the path, and it extends naturally to per-node data. Be ready to say it is a trade-off.
- "What would you improve?" Store the top-N words at each node so suggestions need no subtree walk; compress single-child chains (a radix tree); load real usage data; add typo tolerance.
- "Is the popularity real?" No, it is synthetic and labelled so.
- "Why debounce typing (120 ms)?" So we don't send a request for every keystroke.
