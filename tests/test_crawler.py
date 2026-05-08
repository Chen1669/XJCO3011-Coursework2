"""
test_crawler.py - Unit tests for the Crawler module.

These tests use mock HTML strings to avoid making real network requests,
ensuring tests run quickly and reliably without depending on the internet.
"""

import sys
import os
import pytest
from unittest.mock import patch, MagicMock

# Make src/ importable
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from crawler import Crawler


# ---------------------------------------------------------------------------
# Sample HTML fixtures
# ---------------------------------------------------------------------------

SAMPLE_QUOTES_PAGE_HTML = """
<html>
<head><title>Quotes to Scrape</title></head>
<body>
  <div class="quote">
    <span class="text">The world is a beautiful place.</span>
    <small class="author">Albert Einstein</small>
    <a href="/author/Albert-Einstein">(about)</a>
    <div class="tags">
      <a class="tag" href="/tag/world">world</a>
    </div>
  </div>
  <div class="quote">
    <span class="text">It is our choices that show what we truly are.</span>
    <small class="author">J.K. Rowling</small>
    <a href="/author/J-K-Rowling">(about)</a>
  </div>
  <nav>
    <ul class="pager">
      <li class="next"><a href="/page/2/">Next <span aria-hidden="true">&rarr;</span></a></li>
    </ul>
  </nav>
</body>
</html>
"""

SAMPLE_LAST_PAGE_HTML = """
<html>
<body>
  <div class="quote">
    <span class="text">Final quote on the last page.</span>
    <small class="author">Mark Twain</small>
    <a href="/author/Mark-Twain">(about)</a>
  </div>
  <!-- No "next" pagination link -->
</body>
</html>
"""

SAMPLE_AUTHOR_PAGE_HTML = """
<html>
<body>
  <h3 class="author-title">Albert Einstein</h3>
  <span class="author-born-date">March 14, 1879</span>
  <div class="author-description">
    A famous physicist who developed the theory of relativity.
  </div>
</body>
</html>
"""


# ---------------------------------------------------------------------------
# Tests for extract_text
# ---------------------------------------------------------------------------

class TestExtractText:
    def setup_method(self):
        self.crawler = Crawler()

    def test_extracts_visible_text(self):
        text = self.crawler.extract_text(SAMPLE_QUOTES_PAGE_HTML, "http://example.com/")
        assert "beautiful place" in text
        assert "choices" in text

    def test_removes_script_tags(self):
        html = "<html><body><script>var x = 1;</script><p>Hello world</p></body></html>"
        text = self.crawler.extract_text(html, "http://example.com/")
        assert "var x" not in text
        assert "Hello world" in text

    def test_removes_style_tags(self):
        html = "<html><head><style>body { color: red; }</style></head><body><p>Visible</p></body></html>"
        text = self.crawler.extract_text(html, "http://example.com/")
        assert "color" not in text
        assert "Visible" in text

    def test_empty_html_returns_empty_string(self):
        text = self.crawler.extract_text("", "http://example.com/")
        assert text == "" or text.strip() == ""


# ---------------------------------------------------------------------------
# Tests for get_next_page_url
# ---------------------------------------------------------------------------

class TestGetNextPageUrl:
    def setup_method(self):
        self.crawler = Crawler()

    def test_returns_next_page_url(self):
        next_url = self.crawler.get_next_page_url(
            SAMPLE_QUOTES_PAGE_HTML, "https://quotes.toscrape.com/"
        )
        assert next_url == "https://quotes.toscrape.com/page/2/"

    def test_returns_none_when_no_next_page(self):
        next_url = self.crawler.get_next_page_url(
            SAMPLE_LAST_PAGE_HTML, "https://quotes.toscrape.com/page/10/"
        )
        assert next_url is None

    def test_resolves_relative_url(self):
        html = '<li class="next"><a href="/page/3/">Next</a></li>'
        next_url = self.crawler.get_next_page_url(
            html, "https://quotes.toscrape.com/page/2/"
        )
        assert next_url == "https://quotes.toscrape.com/page/3/"


# ---------------------------------------------------------------------------
# Tests for get_author_urls
# ---------------------------------------------------------------------------

class TestGetAuthorUrls:
    def setup_method(self):
        self.crawler = Crawler()

    def test_extracts_author_urls(self):
        urls = self.crawler.get_author_urls(
            SAMPLE_QUOTES_PAGE_HTML, "https://quotes.toscrape.com/"
        )
        assert "https://quotes.toscrape.com/author/Albert-Einstein" in urls
        assert "https://quotes.toscrape.com/author/J-K-Rowling" in urls

    def test_returns_empty_list_when_no_authors(self):
        html = "<html><body><p>No quotes here.</p></body></html>"
        urls = self.crawler.get_author_urls(html, "https://quotes.toscrape.com/")
        assert urls == []


# ---------------------------------------------------------------------------
# Tests for fetch_page (mocked network)
# ---------------------------------------------------------------------------

class TestFetchPage:
    def setup_method(self):
        self.crawler = Crawler(politeness_window=0)  # No waiting during tests

    @patch("crawler.requests.get")
    def test_fetch_page_success(self, mock_get):
        mock_response = MagicMock()
        mock_response.text = "<html><body>Test</body></html>"
        mock_response.raise_for_status = MagicMock()
        mock_get.return_value = mock_response

        result = self.crawler.fetch_page("https://quotes.toscrape.com/")
        assert result == "<html><body>Test</body></html>"

    @patch("crawler.requests.get")
    def test_fetch_page_skips_visited_url(self, mock_get):
        mock_response = MagicMock()
        mock_response.text = "<html></html>"
        mock_response.raise_for_status = MagicMock()
        mock_get.return_value = mock_response

        url = "https://quotes.toscrape.com/"
        self.crawler.fetch_page(url)
        result = self.crawler.fetch_page(url)  # Second call should be skipped
        assert result is None
        assert mock_get.call_count == 1  # Only one real request made

    @patch("crawler.requests.get")
    def test_fetch_page_handles_http_error(self, mock_get):
        import requests as req
        mock_get.side_effect = req.exceptions.HTTPError("404 Not Found")
        result = self.crawler.fetch_page("https://quotes.toscrape.com/nonexistent/")
        assert result is None

    @patch("crawler.requests.get")
    def test_fetch_page_handles_connection_error(self, mock_get):
        import requests as req
        mock_get.side_effect = req.exceptions.ConnectionError("No connection")
        result = self.crawler.fetch_page("https://quotes.toscrape.com/")
        assert result is None
