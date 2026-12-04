// script.js - the only JavaScript in PRETRIE.
// Its jobs: (1) ask Flask for data, (2) put the answers on the page.

const searchBox = document.getElementById("search");
const suggestionList = document.getElementById("suggestions");
const statsBox = document.getElementById("stats");
const explorerBox = document.getElementById("explorer");
const labResult = document.getElementById("lab-result");

// Ask Flask for JSON. Throws an error with a readable message if something fails.
async function getJSON(url) {
  const response = await fetch(url);
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || "Request failed.");
  return data;
}

// Helper: build an element with a CSS class and text.
function make(tag, className, text) {
  const el = document.createElement(tag);
  if (className) el.className = className;
  if (text !== undefined) el.textContent = text;
  return el;
}

// ---------- Dataset size (shown in the footer; runs once when the page loads) ----------
async function loadInfo() {
  const count = document.getElementById("info-words");
  try {
    const info = await getJSON("/api/info");
    count.textContent = info.word_count.toLocaleString();
  } catch (error) {
    count.textContent = "0";   // dataset could not be loaded
  }
}

// ---------- Live suggestions ----------
function showSuggestions(data) {
  suggestionList.innerHTML = "";
  statsBox.textContent = "";

  if (data.suggestions.length === 0) {
    suggestionList.appendChild(make("li", "hint", `No words start with "${data.prefix}". Try fewer letters.`));
    return;
  }

  const topScore = data.suggestions[0].popularity;   // list is sorted, so first = highest
  data.suggestions.forEach((item) => {
    const row = make("li", "row");
    const word = make("span", "word");
    // Matched letters in amber, the rest normal.
    word.appendChild(make("em", "", item.word.slice(0, data.prefix.length)));
    word.appendChild(document.createTextNode(item.word.slice(data.prefix.length)));

    const bar = make("span", "bar");
    const fill = make("i");
    fill.style.width = Math.max(4, (item.popularity / topScore) * 100) + "%";
    bar.appendChild(fill);

    row.append(word, bar, make("span", "score", item.popularity.toLocaleString()));
    row.addEventListener("click", () => { searchBox.value = item.word; update(); });
    suggestionList.appendChild(row);
  });

  const s = data.stats;
  statsBox.textContent =
    `Showing ${data.suggestions.length} of ${s.total_matches.toLocaleString()} matches. ` +
    `Trie visited ${(s.prefix_nodes + s.subtree_nodes).toLocaleString()} nodes ` +
    `(${s.prefix_nodes} walking the prefix, ${s.subtree_nodes.toLocaleString()} collecting matches).`;
}

// ---------- Trie Explorer ----------
function showExplorer(data) {
  explorerBox.innerHTML = "";
  const path = make("div", "path");

  data.steps.forEach((step) => {
    const column = make("div", "step");
    column.appendChild(make("div", step.found ? "node" : "node missing", step.letter));
    const branches = make("div", "branches");
    step.branches.forEach((b) => {
      const chip = make("span", b.letter === step.letter ? "chip chosen" : "chip", `${b.letter} ${b.words.toLocaleString()}`);
      branches.appendChild(chip);
    });
    column.appendChild(branches);
    path.appendChild(column);
  });
  explorerBox.appendChild(path);

  let message;
  if (!data.found) {
    message = "The path stops here: no word continues with that letter, so the Trie gives up after a few steps instead of searching everything.";
  } else if (data.next_letters.length === 0) {
    message = "This is the end of a branch: the prefix is a complete word with nothing after it.";
  } else {
    const next = data.next_letters.map((b) => `${b.letter} (${b.words.toLocaleString()})`).join(", ");
    message = (data.is_word ? "Your prefix is itself a word. " : "") + "Letters that can come next: " + next;
  }
  explorerBox.appendChild(make("p", "explorer-note", message));
}

// ---------- Called on every keystroke (after a short pause) ----------
async function update() {
  const prefix = searchBox.value.trim().toLowerCase();

  if (prefix === "") {                       // empty search: reset everything
    suggestionList.innerHTML = "";
    suggestionList.appendChild(make("li", "hint", "Start typing to see the most popular matching words."));
    statsBox.textContent = "";
    explorerBox.innerHTML = "";
    explorerBox.appendChild(make("p", "hint-dark", "Type in the search bar to see the path."));
    return;
  }

  try {
    const q = encodeURIComponent(prefix);
    const [suggest, explore] = await Promise.all([
      getJSON("/api/suggest?prefix=" + q),
      getJSON("/api/explore?prefix=" + q),
    ]);
    // If the user kept typing while we waited, ignore this old answer.
    if (searchBox.value.trim().toLowerCase() !== prefix) return;
    showSuggestions(suggest);
    showExplorer(explore);
  } catch (error) {
    suggestionList.innerHTML = "";
    suggestionList.appendChild(make("li", "hint error", "Could not reach the server. Is app.py running?"));
  }
}

// Wait 120 ms after the last keystroke so we don't send a request for every single key.
let timer;
searchBox.addEventListener("input", () => {
  clearTimeout(timer);
  timer = setTimeout(update, 120);
});

// ---------- Performance Lab ----------
function formatTime(us) {
  return us >= 1000 ? (us / 1000).toFixed(2) + " ms" : us.toFixed(1) + " µs";
}

function showLab(r) {
  labResult.innerHTML = "";
  const maxTime = Math.max(r.trie.time_us, r.linear.time_us);

  // Small helper that builds one result card.
  function card(title, className, time, lines) {
    const box = make("div", "lab-card " + className);
    box.appendChild(make("h3", "", title));
    box.appendChild(make("div", "big", formatTime(time)));
    const bar = make("div", "timebar");
    const fill = make("i");
    fill.style.width = Math.max(2, (time / maxTime) * 100) + "%";
    bar.appendChild(fill);
    box.appendChild(bar);
    lines.forEach((l) => box.appendChild(make("p", "", l)));
    return box;
  }

  const grid = make("div", "lab-grid");
  grid.appendChild(card("Trie", "trie", r.trie.time_us, [
    `${r.trie.nodes_visited.toLocaleString()} nodes visited`,
    `${r.trie.prefix_nodes} on the prefix walk + ${r.trie.subtree_nodes.toLocaleString()} under it`,
  ]));
  grid.appendChild(card("Linear Search", "linear", r.linear.time_us, [
    `${r.linear.words_checked.toLocaleString()} words checked`,
    `${r.linear.char_comparisons.toLocaleString()} letters compared`,
  ]));
  labResult.appendChild(grid);

  const verdict = r.same_results ? "Both methods returned identical suggestions." : "Warning: the two methods disagree.";
  let summary = `"${r.prefix}" has ${r.total_matches.toLocaleString()} matching words. ${verdict} `;
  if (r.speedup) summary += `Measured time: the Trie was about ${r.speedup}x faster (average of ${r.runs} runs).`;
  if (r.total_matches > 2000) summary += " Many matches means the Trie must visit many nodes too, so its advantage is smaller for short prefixes.";
  labResult.appendChild(make("p", "summary", summary));
}

document.getElementById("run-lab").addEventListener("click", async () => {
  const prefix = searchBox.value.trim().toLowerCase();
  labResult.innerHTML = "";
  if (prefix === "") {
    labResult.appendChild(make("p", "summary", "Type a prefix in the search bar first."));
    return;
  }
  labResult.appendChild(make("p", "summary", "Running both searches..."));
  try {
    showLab(await getJSON("/api/compare?prefix=" + encodeURIComponent(prefix)));
  } catch (error) {
    labResult.innerHTML = "";
    labResult.appendChild(make("p", "summary error", error.message));
  }
});

loadInfo();
