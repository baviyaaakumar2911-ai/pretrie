"""
analytics.py - Linear Search + the Trie vs Linear comparison.

IMPORTANT - what each number measures (they are NOT the same operation):
  Linear Search:
    words_checked      = how many words in the dataset we looked at
    char_comparisons   = how many single letters we compared
  Trie:
    nodes_visited      = how many tree nodes we stepped onto
                         (prefix walk + walk over the matching subtree)
We show both side by side, but a "node visit" and a "word check" are
different units of work. Real running time (microseconds) is measured too.
"""
import time


def linear_search(words, prefix, limit=10):
    """
    Check EVERY word, one by one, and keep those starting with the prefix.
    `words` is a list of (word, popularity) pairs.
    """
    stats = {"words_checked": 0, "char_comparisons": 0, "total_matches": 0}
    matches = []
    for word, popularity in words:
        stats["words_checked"] += 1
        is_match = len(word) >= len(prefix)
        if is_match:
            for i in range(len(prefix)):
                stats["char_comparisons"] += 1
                if word[i] != prefix[i]:
                    is_match = False
                    break              # stop at the first wrong letter
        if is_match:
            matches.append((word, popularity))

    stats["total_matches"] = len(matches)
    matches.sort(key=lambda m: (-m[1], m[0]))
    results = [{"word": w, "popularity": p} for w, p in matches[:limit]]
    return results, stats


def compare(trie, words, prefix, limit=10, runs=20):
    """Run both searches and report counts and average time per search."""
    trie_results, trie_stats = trie.autocomplete(prefix, limit)
    lin_results, lin_stats = linear_search(words, prefix, limit)

    # Real timing: repeat several times and average, because one run is too noisy.
    start = time.perf_counter()
    for _ in range(runs):
        trie.autocomplete(prefix, limit)
    trie_us = (time.perf_counter() - start) / runs * 1_000_000

    start = time.perf_counter()
    for _ in range(runs):
        linear_search(words, prefix, limit)
    lin_us = (time.perf_counter() - start) / runs * 1_000_000

    trie_nodes = trie_stats["prefix_nodes"] + trie_stats["subtree_nodes"]
    return {
        "prefix": prefix,
        "same_results": trie_results == lin_results,
        "total_matches": trie_stats["total_matches"],
        "trie": {"nodes_visited": trie_nodes,
                 "prefix_nodes": trie_stats["prefix_nodes"],
                 "subtree_nodes": trie_stats["subtree_nodes"],
                 "time_us": round(trie_us, 1)},
        "linear": {"words_checked": lin_stats["words_checked"],
                   "char_comparisons": lin_stats["char_comparisons"],
                   "time_us": round(lin_us, 1)},
        "speedup": round(lin_us / trie_us, 1) if trie_us > 0 else None,
        "runs": runs,
    }
