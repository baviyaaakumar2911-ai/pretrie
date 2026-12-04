# PRETRIE - Autocomplete Engine

Type a prefix, get the most popular matching words. A Trie finds them; Linear Search is the comparison.
Stack: Python + Flask, HTML/CSS, a little JavaScript, JSON data.

## Run it (macOS)
```bash
cd PRETRIE
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 app.py
```
Open **http://127.0.0.1:5001** in your browser. Stop the server with `Ctrl + C`.

Run the automatic tests: `python3 tests.py`

## Files
| File | Job |
|------|-----|
| `app.py` | Flask server: loads the data, answers browser requests |
| `trie.py` | The Trie: insert, prefix walk, autocomplete, explorer data |
| `analytics.py` | Linear Search and the Trie-vs-Linear comparison |
| `templates/index.html` | The page structure |
| `static/style.css` | Colours, layout, animation |
| `static/script.js` | Talks to Flask and draws the results |
| `data/words.json` | The dataset (words + popularity) |
| `make_dataset.py` | Script that generated `words.json` (optional, run once) |
| `tests.py` | Automatic checks |

## About the data
Words come from a standard English dictionary. **Popularity scores are synthetic** (random, fixed seed,
short words boosted). They are not real usage data. To use real data, replace `data/words.json`
keeping the same format: `{"meta": {...}, "words": [{"word": "car", "popularity": 120}, ...]}`.
