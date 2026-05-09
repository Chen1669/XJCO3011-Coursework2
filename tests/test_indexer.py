"""
test_indexer.py - Unit tests for the Indexer module.

Tests cover tokenisation, index construction, persistence (save/load),
and query helpers.
"""

import sys
import os
import json
import pytest
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from indexer import Indexer


# ---------------------------------------------------------------------------
# Sample data
# ---------------------------------------------------------------------------

SAMPLE_PAGES = {
    "https://example.com/page1": "The world is a beautiful place. The world is full of wonder.",
    "https://example.com/page2": "It is our choices that show what we truly are.",
    "https://example.com/page3": "The world needs more kindness.",
}


# ---------------------------------------------------------------------------
# Tests for tokenize
# ---------------------------------------------------------------------------

class TestTokenize:
    def setup_method(self):
        self.indexer = Indexer()

    def test_basic_tokenisation(self):
        tokens = self.indexer.tokenize("Hello World")
        assert tokens == ["hello", "world"]

    def test_case_insensitive(self):
        tokens = self.indexer.tokenize("Good GOOD good")
        assert tokens == ["good", "good", "good"]

    def test_strips_punctuation(self):
        tokens = self.indexer.tokenize("Hello, world! It's great.")
        assert "hello" in tokens
        assert "world" in tokens

    def test_empty_string(self):
        tokens = self.indexer.tokenize("")
        assert tokens == []

    def test_numbers_are_included(self):
        tokens = self.indexer.tokenize("There are 10000 ways.")
        assert "10000" in tokens

    def test_hyphenated_words(self):
        # Hyphens are not word characters; each part is a separate token
        tokens = self.indexer.tokenize("well-known fact")
        assert "well" in tokens
        assert "known" in tokens


# ---------------------------------------------------------------------------
# Tests for build_index
# ---------------------------------------------------------------------------

class TestBuildIndex:
    def setup_method(self):
        self.indexer = Indexer()
        self.indexer.build_index(SAMPLE_PAGES)

    def test_index_contains_expected_words(self):
        assert "world" in self.indexer.index
        assert "choices" in self.indexer.index

    def test_frequency_is_correct(self):
        # "world" appears twice in page1 and once in page3
        assert self.indexer.index["world"]["https://example.com/page1"]["frequency"] == 2
        assert self.indexer.index["world"]["https://example.com/page3"]["frequency"] == 1

    def test_word_not_in_page_is_absent(self):
        # "kindness" only appears in page3
        assert "https://example.com/page1" not in self.indexer.index.get("kindness", {})

    def test_positions_are_recorded(self):
        positions = self.indexer.index["world"]["https://example.com/page1"]["positions"]
        assert isinstance(positions, list)
        assert len(positions) == 2  # "world" appears twice

    def test_case_insensitive_indexing(self):
        # All words should be stored lowercase
        for word in self.indexer.index:
            assert word == word.lower()

    def test_empty_pages_data(self):
        indexer = Indexer()
        indexer.build_index({})
        assert indexer.index == {}

    def test_rebuild_resets_previous_index(self):
        self.indexer.build_index({"https://new.com/": "completely new content"})
        assert "world" not in self.indexer.index
        assert "completely" in self.indexer.index


# ---------------------------------------------------------------------------
# Tests for save and load
# ---------------------------------------------------------------------------

class TestSaveLoad:
    def test_save_creates_file(self):
        indexer = Indexer()
        indexer.build_index(SAMPLE_PAGES)
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, "test_index.json")
            indexer.save(filepath)
            assert os.path.exists(filepath)

    def test_saved_file_is_valid_json(self):
        indexer = Indexer()
        indexer.build_index(SAMPLE_PAGES)
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, "test_index.json")
            indexer.save(filepath)
            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
            assert isinstance(data, dict)

    def test_load_restores_index(self):
        indexer_a = Indexer()
        indexer_a.build_index(SAMPLE_PAGES)
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, "test_index.json")
            indexer_a.save(filepath)

            indexer_b = Indexer()
            success = indexer_b.load(filepath)
            assert success is True
            assert indexer_b.index == indexer_a.index

    def test_load_returns_false_for_missing_file(self):
        indexer = Indexer()
        result = indexer.load("/nonexistent/path/index.json")
        assert result is False


# ---------------------------------------------------------------------------
# Tests for get_word_stats and is_loaded
# ---------------------------------------------------------------------------

class TestHelpers:
    def setup_method(self):
        self.indexer = Indexer()
        self.indexer.build_index(SAMPLE_PAGES)

    def test_get_word_stats_existing_word(self):
        stats = self.indexer.get_word_stats("world")
        assert stats is not None
        assert "https://example.com/page1" in stats

    def test_get_word_stats_case_insensitive(self):
        stats_lower = self.indexer.get_word_stats("world")
        stats_upper = self.indexer.get_word_stats("WORLD")
        assert stats_lower == stats_upper

    def test_get_word_stats_missing_word(self):
        stats = self.indexer.get_word_stats("nonexistentword")
        assert stats is None

    def test_is_loaded_true_after_build(self):
        assert self.indexer.is_loaded() is True

    def test_is_loaded_false_on_empty_indexer(self):
        empty_indexer = Indexer()
        assert empty_indexer.is_loaded() is False
