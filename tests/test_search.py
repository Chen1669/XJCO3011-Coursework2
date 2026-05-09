"""
test_search.py - Unit tests for the SearchEngine module.

Tests use a manually constructed index to verify the correctness of the
print_word and find methods without relying on real crawled data.
"""

import sys
import os
import pytest
from io import StringIO
from unittest.mock import patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from indexer import Indexer
from search import SearchEngine


# ---------------------------------------------------------------------------
# Fixture: pre-built index
# ---------------------------------------------------------------------------

def make_search_engine() -> SearchEngine:
    """
    Create a SearchEngine backed by a small hand-crafted inverted index.
    """
    indexer = Indexer()
    indexer.index = {
        "world": {
            "https://example.com/page1": {"frequency": 3, "positions": [4, 20, 55]},
            "https://example.com/page3": {"frequency": 1, "positions": [10]},
        },
        "beautiful": {
            "https://example.com/page1": {"frequency": 2, "positions": [10, 60]},
        },
        "choices": {
            "https://example.com/page2": {"frequency": 1, "positions": [15]},
        },
        "good": {
            "https://example.com/page1": {"frequency": 1, "positions": [5]},
            "https://example.com/page2": {"frequency": 2, "positions": [0, 30]},
        },
        "friends": {
            "https://example.com/page2": {"frequency": 1, "positions": [8]},
        },
    }
    return SearchEngine(indexer)


# ---------------------------------------------------------------------------
# Tests for print_word
# ---------------------------------------------------------------------------

class TestPrintWord:
    def setup_method(self):
        self.engine = make_search_engine()

    def test_print_existing_word(self, capsys):
        self.engine.print_word("world")
        captured = capsys.readouterr()
        assert "world" in captured.out
        assert "https://example.com/page1" in captured.out
        assert "https://example.com/page3" in captured.out

    def test_print_case_insensitive(self, capsys):
        self.engine.print_word("WORLD")
        captured = capsys.readouterr()
        assert "world" in captured.out

    def test_print_missing_word(self, capsys):
        self.engine.print_word("nonexistent")
        captured = capsys.readouterr()
        assert "not found" in captured.out.lower()

    def test_print_empty_word(self, capsys):
        self.engine.print_word("")
        captured = capsys.readouterr()
        assert "usage" in captured.out.lower() or "print" in captured.out.lower()

    def test_print_shows_frequency(self, capsys):
        self.engine.print_word("world")
        captured = capsys.readouterr()
        assert "3" in captured.out  # page1 has frequency 3

    def test_print_without_index_loaded(self, capsys):
        empty_engine = SearchEngine(Indexer())
        empty_engine.print_word("world")
        captured = capsys.readouterr()
        assert "no index" in captured.out.lower() or "build" in captured.out.lower() or "load" in captured.out.lower()


# ---------------------------------------------------------------------------
# Tests for find
# ---------------------------------------------------------------------------

class TestFind:
    def setup_method(self):
        self.engine = make_search_engine()

    def test_find_single_word(self, capsys):
        self.engine.find("world")
        captured = capsys.readouterr()
        assert "https://example.com/page1" in captured.out
        assert "https://example.com/page3" in captured.out

    def test_find_multi_word_intersection(self, capsys):
        # "good" is in page1 and page2; "friends" is only in page2
        # Intersection should be page2 only
        self.engine.find("good friends")
        captured = capsys.readouterr()
        assert "https://example.com/page2" in captured.out
        assert "https://example.com/page1" not in captured.out

    def test_find_no_results_when_no_intersection(self, capsys):
        # "world" is in page1 and page3; "choices" is only in page2
        # Intersection is empty
        self.engine.find("world choices")
        captured = capsys.readouterr()
        assert "no pages found" in captured.out.lower()

    def test_find_word_not_in_index(self, capsys):
        self.engine.find("nonexistentword")
        captured = capsys.readouterr()
        assert "not found" in captured.out.lower()

    def test_find_empty_query(self, capsys):
        self.engine.find("")
        captured = capsys.readouterr()
        assert "usage" in captured.out.lower() or "find" in captured.out.lower()

    def test_find_case_insensitive(self, capsys):
        self.engine.find("WORLD")
        captured = capsys.readouterr()
        assert "https://example.com/page1" in captured.out

    def test_find_deduplicates_query_words(self, capsys):
        # "world world" should behave the same as "world"
        self.engine.find("world world")
        captured = capsys.readouterr()
        assert "https://example.com/page1" in captured.out

    def test_find_without_index_loaded(self, capsys):
        empty_engine = SearchEngine(Indexer())
        empty_engine.find("world")
        captured = capsys.readouterr()
        assert "no index" in captured.out.lower() or "build" in captured.out.lower() or "load" in captured.out.lower()

    def test_find_ranking_by_frequency(self, capsys):
        # "world" appears 3 times in page1 and 1 time in page3
        # page1 should appear before page3 in the output
        self.engine.find("world")
        captured = capsys.readouterr()
        pos_page1 = captured.out.find("page1")
        pos_page3 = captured.out.find("page3")
        assert pos_page1 < pos_page3  # page1 ranked higher
