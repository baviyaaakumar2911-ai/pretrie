"""
app.py - the Flask web server. It connects the browser (frontend) to the Trie (backend).

The browser asks for URLs like /api/suggest?prefix=car and Flask answers with JSON.
"""
import json
import os

from flask import Flask, jsonify, render_template, request

from analytics import compare
from trie import Trie

app = Flask(__name__)
DATA_FILE = os.path.join(os.path.dirname(__file__), "data", "words.json")

trie = Trie()
words = []          # plain list of (word, popularity) - used by Linear Search
dataset_meta = {}


def load_data():
    """Read words.json and fill BOTH the Trie and the plain list."""
    global dataset_meta
    with open(DATA_FILE, encoding="utf-8") as f:
        data = json.load(f)
    dataset_meta = data.get("meta", {})
    for row in data["words"]:
        word = row["word"].lower()
        trie.insert(word, row["popularity"])
        words.append((word, row["popularity"]))


try:
    load_data()
    print(f"Loaded {trie.word_count} words into the Trie ({trie.node_count} nodes).")
except (FileNotFoundError, json.JSONDecodeError, KeyError) as error:
    print("ERROR: could not load data/words.json ->", error)


def clean_prefix():
    """Read ?prefix= from the URL: lowercase it and remove spaces."""
    return request.args.get("prefix", "").strip().lower()


def clean_limit():
    """Read ?limit= (default 10, allowed 1-50)."""
    try:
        return max(1, min(50, int(request.args.get("limit", 10))))
    except ValueError:
        return 10


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/info")
def info():
    """Dataset information card."""
    return jsonify({
        "word_count": trie.word_count,
        "node_count": trie.node_count,
        "source": dataset_meta.get("source", "unknown"),
        "popularity_note": dataset_meta.get("popularity_note", ""),
    })


@app.route("/api/suggest")
def suggest():
    prefix = clean_prefix()
    if not prefix:
        return jsonify({"prefix": "", "suggestions": [], "stats": {}})
    suggestions, stats = trie.autocomplete(prefix, clean_limit())
    return jsonify({"prefix": prefix, "suggestions": suggestions, "stats": stats})


@app.route("/api/explore")
def explore():
    prefix = clean_prefix()
    if not prefix:
        return jsonify({"error": "Type a prefix first."}), 400
    return jsonify(trie.explore(prefix))


@app.route("/api/compare")
def compare_route():
    prefix = clean_prefix()
    if not prefix:
        return jsonify({"error": "Type a prefix first."}), 400
    return jsonify(compare(trie, words, prefix, clean_limit()))


@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Page not found."}), 404


@app.errorhandler(500)
def server_error(error):
    return jsonify({"error": "Something went wrong on the server."}), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5001))
    app.run(host="0.0.0.0", port=port, debug=False)  # port 5001: macOS uses 5000 for AirPlay
