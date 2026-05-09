"""
search.py - Search Engine Module for XJCO3011 Coursework 2

This module implements the 'print' and 'find' commands. It operates on an
already-loaded Indexer instance.

- print <word>  : Display the inverted index entry for a single word.
- find <query>  : Return all pages that contain every word in the query
                  (AND semantics). Results are ranked by total combined
                  frequency across all query terms.
"""

from indexer import Indexer


class SearchEngine:
    """
    Provides search functionality over a loaded inverted index.
    """

    def __init__(self, indexer: Indexer):
        """
        Initialise the search engine with a reference to an Indexer.

        Args:
            indexer: An Indexer instance (may or may not have data loaded yet).
        """
        self.indexer = indexer

    # ------------------------------------------------------------------
    # Guard helper
    # ------------------------------------------------------------------

    def _require_index(self) -> bool:
        """
        Check that the index has been loaded before executing a query.

        Returns:
            True if the index is ready, False otherwise.
        """
        if not self.indexer.is_loaded():
            print(
                "[Search] No index loaded. "
                "Please run 'build' or 'load' first."
            )
            return False
        return True

    # ------------------------------------------------------------------
    # print command
    # ------------------------------------------------------------------

    def print_word(self, word: str) -> None:
        """
        Display the inverted index entry for a single word.

        Output format:
            Word: "example"
            Found in 3 page(s):
              [1] https://...  (frequency: 5, positions: [10, 42, 99])
              ...

        Args:
            word: The word whose index entry should be printed.
        """
        if not self._require_index():
            return

        word = word.strip().lower()
        if not word:
            print("[Search] Usage: print <word>")
            return

        stats = self.indexer.get_word_stats(word)

        if stats is None:
            print(f'[Search] Word "{word}" not found in the index.')
            return

        print(f'\nInverted index for "{word}":')
        print(f"  Found in {len(stats)} page(s):\n")

        # Sort pages by frequency (descending) for readability
        sorted_pages = sorted(
            stats.items(), key=lambda item: item[1]["frequency"], reverse=True
        )

        for i, (url, data) in enumerate(sorted_pages, start=1):
            freq = data["frequency"]
            positions = data["positions"]
            # Show at most 10 positions to keep output concise
            pos_preview = positions[:10]
            pos_str = str(pos_preview)
            if len(positions) > 10:
                pos_str = pos_str[:-1] + f", ... ({len(positions)} total)]"
            print(f"  [{i}] {url}")
            print(f"       frequency: {freq}, positions: {pos_str}")
        print()

    # ------------------------------------------------------------------
    # find command
    # ------------------------------------------------------------------

    def find(self, query: str) -> None:
        """
        Find all pages that contain every word in the query (AND logic).

        For a multi-word query the result is the intersection of the URL sets
        for each individual word. Results are ranked by the sum of per-page
        frequencies across all query terms (highest first).

        Args:
            query: One or more space-separated search terms.
        """
        if not self._require_index():
            return

        query = query.strip()
        if not query:
            print("[Search] Usage: find <query>")
            return

        words = self.indexer.tokenize(query)
        if not words:
            print("[Search] Query contains no valid words.")
            return

        # Deduplicate while preserving order
        seen = set()
        unique_words = []
        for w in words:
            if w not in seen:
                seen.add(w)
                unique_words.append(w)

        # Gather URL sets for each word
        url_sets = []
        missing_words = []

        for word in unique_words:
            stats = self.indexer.get_word_stats(word)
            if stats is None:
                missing_words.append(word)
            else:
                url_sets.append(set(stats.keys()))

        if missing_words:
            print(
                f'[Search] The following word(s) were not found in the index: '
                f'{", ".join(missing_words)}'
            )
            print("[Search] No results (AND query requires all words to be present).")
            return

        # Intersection of all URL sets
        result_urls = set.intersection(*url_sets)

        if not result_urls:
            print(
                f'[Search] No pages found containing all of: '
                f'{", ".join(unique_words)}'
            )
            return

        # Rank results by combined frequency across all query terms
        def combined_frequency(url: str) -> int:
            total = 0
            for word in unique_words:
                stats = self.indexer.get_word_stats(word)
                if stats and url in stats:
                    total += stats[url]["frequency"]
            return total

        ranked = sorted(result_urls, key=combined_frequency, reverse=True)

        print(
            f'\n[Search] Found {len(ranked)} page(s) containing '
            f'"{query}":\n'
        )
        for i, url in enumerate(ranked, start=1):
            freq_info = []
            for word in unique_words:
                stats = self.indexer.get_word_stats(word)
                if stats and url in stats:
                    freq_info.append(f'"{word}": {stats[url]["frequency"]}')
            print(f"  [{i}] {url}")
            print(f"       frequencies — {', '.join(freq_info)}")
        print()
