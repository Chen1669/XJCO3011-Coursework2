"""
indexer.py - Inverted Index Module for XJCO3011 Coursework 2

This module builds an inverted index from the text content collected by the
crawler. The index stores, for each word, a mapping of URLs to statistics
including frequency (count of occurrences) and positions (character offsets).

Index structure:
{
    "word": {
        "https://example.com/page1": {
            "frequency": 3,
            "positions": [12, 45, 102]
        },
        ...
    },
    ...
}
"""

import json
import re
import os


class Indexer:
    """
    Builds, saves, and loads an inverted index from crawled page data.
    """

    DEFAULT_INDEX_PATH = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "data",
        "index.json",
    )

    def __init__(self):
        """Initialise the indexer with an empty index."""
        self.index: dict = {}
        # {word: {url: {"frequency": int, "positions": [int, ...]}}}

    # ------------------------------------------------------------------
    # Tokenisation
    # ------------------------------------------------------------------

    def tokenize(self, text: str) -> list[str]:
        """
        Split a text string into a list of lowercase word tokens.

        Punctuation and non-alphanumeric characters are stripped. The search
        is case-insensitive, so all tokens are lowercased.

        Args:
            text: The raw text string to tokenise.

        Returns:
            A list of lowercase word tokens.
        """
        return re.findall(r"\b[a-zA-Z0-9]+\b", text.lower())

    def tokenize_with_positions(self, text: str) -> list[tuple[str, int]]:
        """
        Tokenise text and return each token together with its character position.

        Args:
            text: The raw text string to tokenise.

        Returns:
            A list of (token, position) tuples where position is the start
            index of the match in the lowercased text.
        """
        lowered = text.lower()
        return [
            (match.group(), match.start())
            for match in re.finditer(r"\b[a-zA-Z0-9]+\b", lowered)
        ]

    # ------------------------------------------------------------------
    # Index construction
    # ------------------------------------------------------------------

    def build_index(self, pages_data: dict) -> None:
        """
        Build the inverted index from a dictionary of {url: text} pairs.

        For each page, every word token is recorded in the index along with
        its frequency and the character positions at which it appears.

        Args:
            pages_data: A dict mapping page URLs to their extracted text content.
        """
        self.index = {}  # Reset index before building

        for url, text in pages_data.items():
            tokens_with_pos = self.tokenize_with_positions(text)

            for word, position in tokens_with_pos:
                # Ensure the word has an entry in the index
                if word not in self.index:
                    self.index[word] = {}

                # Ensure the URL has an entry under this word
                if url not in self.index[word]:
                    self.index[word][url] = {"frequency": 0, "positions": []}

                self.index[word][url]["frequency"] += 1
                self.index[word][url]["positions"].append(position)

        total_words = len(self.index)
        total_pages = len(pages_data)
        print(
            f"[Indexer] Index built: {total_words} unique words across "
            f"{total_pages} pages."
        )

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------

    def save(self, filepath: str = None) -> None:
        """
        Serialise the inverted index to a JSON file on disk.

        The output directory is created automatically if it does not exist.

        Args:
            filepath: Destination file path. Defaults to data/index.json.
        """
        filepath = filepath or self.DEFAULT_INDEX_PATH
        os.makedirs(os.path.dirname(filepath), exist_ok=True)

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(self.index, f, indent=2, ensure_ascii=False)

        size_kb = os.path.getsize(filepath) / 1024
        print(f"[Indexer] Index saved to '{filepath}' ({size_kb:.1f} KB).")

    def load(self, filepath: str = None) -> bool:
        """
        Deserialise the inverted index from a JSON file on disk.

        Args:
            filepath: Source file path. Defaults to data/index.json.

        Returns:
            True if the index was loaded successfully, False otherwise.
        """
        filepath = filepath or self.DEFAULT_INDEX_PATH

        if not os.path.exists(filepath):
            print(
                f"[Indexer] Index file not found at '{filepath}'. "
                "Please run the 'build' command first."
            )
            return False

        with open(filepath, "r", encoding="utf-8") as f:
            self.index = json.load(f)

        total_words = len(self.index)
        print(
            f"[Indexer] Index loaded from '{filepath}' "
            f"({total_words} unique words)."
        )
        return True

    # ------------------------------------------------------------------
    # Query helpers
    # ------------------------------------------------------------------

    def get_word_stats(self, word: str) -> dict | None:
        """
        Return the index entry for a given word.

        Args:
            word: The word to look up (case-insensitive).

        Returns:
            A dict of {url: {"frequency": int, "positions": [...]}} or None
            if the word is not in the index.
        """
        return self.index.get(word.lower())

    def is_loaded(self) -> bool:
        """Return True if the index contains at least one entry."""
        return len(self.index) > 0
