"""
trie.py - the Trie data structure (the heart of PRETRIE).

A Trie is a tree where each node stands for ONE letter.
Walking from the root down to a node spells a prefix.
Example, after inserting "car" and "cat":

    root -> c -> a -> r   (word: car)
                 \\-> t   (word: cat)
"""


class TrieNode:
    def __init__(self):
        self.children = {}        # letter -> TrieNode  (e.g. {"a": <node>, "o": <node>})
        self.is_word = False      # True if a complete word ends at this node
        self.popularity = 0       # popularity score (only meaningful if is_word)


class Trie:
    def __init__(self):
        self.root = TrieNode()
        self.word_count = 0
        self.node_count = 1       # the root counts as one node

    # ---------- INSERT ----------
    def insert(self, word, popularity):
        """Add one word. Walk down letter by letter, creating nodes that don't exist yet."""
        node = self.root
        for letter in word:
            if letter not in node.children:
                node.children[letter] = TrieNode()
                self.node_count += 1
            node = node.children[letter]
        if not node.is_word:
            self.word_count += 1
        node.is_word = True
        node.popularity = popularity

    # ---------- FIND THE PREFIX ----------
    def find_prefix(self, prefix):
        """
        Walk down the Trie following the prefix letters.
        Returns (node, path, visited):
          node    - the node where the prefix ends (None if prefix doesn't exist)
          path    - list of letters we successfully walked through
          visited - number of nodes we stepped onto
        """
        node = self.root
        path = []
        visited = 0
        for letter in prefix:
            if letter not in node.children:
                return None, path, visited
            node = node.children[letter]
            path.append(letter)
            visited += 1
        return node, path, visited

    # ---------- AUTOCOMPLETE ----------
    def autocomplete(self, prefix, limit=10):
        """
        Return the `limit` most popular words that start with `prefix`.
        Also returns a stats dictionary describing how much work was done.
        """
        node, path, prefix_visited = self.find_prefix(prefix)
        stats = {"prefix_nodes": prefix_visited, "subtree_nodes": 0, "total_matches": 0}
        if node is None:
            return [], stats                      # no word starts with this prefix

        # Collect every word below this node (iterative depth-first search).
        matches = []
        stack = [(node, prefix)]
        while stack:
            current, text = stack.pop()
            stats["subtree_nodes"] += 1
            if current.is_word:
                matches.append((text, current.popularity))
            for letter, child in current.children.items():
                stack.append((child, text + letter))

        stats["total_matches"] = len(matches)
        # Popularity ranking: highest score first (ties: alphabetical).
        matches.sort(key=lambda m: (-m[1], m[0]))
        results = [{"word": w, "popularity": p} for w, p in matches[:limit]]
        return results, stats

    # ---------- TRIE EXPLORER DATA ----------
    def explore(self, prefix):
        """
        Describe the walk for the visual explorer: for every step, which letter
        we took and which letters could have come next (with how many words
        live under each branch).
        """
        steps = []
        node = self.root
        found = True
        for letter in prefix:
            options = {l: self._count_words(c) for l, c in node.children.items()}
            if letter not in node.children:
                steps.append({"letter": letter, "found": False,
                              "branches": self._top_branches(options, 6, letter)})
                found = False
                break
            node = node.children[letter]
            steps.append({"letter": letter, "found": True,
                          "branches": self._top_branches(options, 6, letter)})
        next_letters = {}
        if found:
            next_letters = {l: self._count_words(c) for l, c in node.children.items()}
        return {
            "steps": steps,
            "found": found,
            "next_letters": self._top_branches(next_letters, 12),
            "is_word": bool(found and node.is_word),
        }

    def _count_words(self, node):
        """Count complete words at or below a node."""
        count, stack = 0, [node]
        while stack:
            n = stack.pop()
            if n.is_word:
                count += 1
            stack.extend(n.children.values())
        return count

    @staticmethod
    def _top_branches(options, limit=6, keep=None):
        """Biggest branches first. `keep` = a letter that must stay in the list."""
        ranked = sorted(options.items(), key=lambda item: -item[1])[:limit]
        if keep in options and keep not in [l for l, _ in ranked]:
            ranked[-1] = (keep, options[keep])
        return [{"letter": l, "words": c} for l, c in ranked]
