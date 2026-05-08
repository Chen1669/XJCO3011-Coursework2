"""
crawler.py - Web Crawler Module for XJCO3011 Coursework 2

This module is responsible for crawling all pages of https://quotes.toscrape.com/
and extracting text content from each page. It strictly observes a politeness
window of at least 6 seconds between successive requests.
"""

import requests
from bs4 import BeautifulSoup
import time
from urllib.parse import urljoin, urlparse


class Crawler:
    """
    A web crawler that traverses all pages of the target website and
    collects text content for indexing.
    """

    BASE_URL = "https://quotes.toscrape.com/"
    POLITENESS_WINDOW = 6  # seconds between requests

    def __init__(self, base_url: str = None, politeness_window: int = None):
        """
        Initialise the crawler.

        Args:
            base_url: The starting URL to crawl. Defaults to quotes.toscrape.com.
            politeness_window: Seconds to wait between requests. Defaults to 6.
        """
        self.base_url = base_url or self.BASE_URL
        self.politeness_window = politeness_window if politeness_window is not None else self.POLITENESS_WINDOW
        self.visited_urls: set = set()
        self.pages_data: dict = {}  # {url: text_content}

    def fetch_page(self, url: str) -> str | None:
        """
        Fetch the HTML content of a single URL.

        Observes the politeness window after each successful request.
        Returns None if the URL has already been visited or a network error occurs.

        Args:
            url: The URL to fetch.

        Returns:
            HTML string on success, None on failure or if already visited.
        """
        # Normalise URL: remove trailing slash inconsistencies
        normalised = url.rstrip("/")
        if normalised in self.visited_urls:
            return None

        print(f"[Crawler] Fetching: {url}")
        try:
            headers = {
                "User-Agent": (
                    "Mozilla/5.0 (compatible; XJCO3011-Crawler/1.0; "
                    "+https://quotes.toscrape.com/)"
                )
            }
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            self.visited_urls.add(normalised)

            # Observe politeness window
            print(f"[Crawler] Waiting {self.politeness_window}s (politeness window)...")
            time.sleep(self.politeness_window)

            return response.text

        except requests.exceptions.HTTPError as e:
            print(f"[Crawler] HTTP error for {url}: {e}")
        except requests.exceptions.ConnectionError as e:
            print(f"[Crawler] Connection error for {url}: {e}")
        except requests.exceptions.Timeout:
            print(f"[Crawler] Request timed out for {url}")
        except requests.exceptions.RequestException as e:
            print(f"[Crawler] Unexpected error for {url}: {e}")

        return None

    def extract_text(self, html: str, url: str) -> str:
        """
        Extract all visible text content from an HTML page.

        Removes script and style elements before extraction to avoid
        including JavaScript or CSS code in the index.

        Args:
            html: Raw HTML string.
            url:  The source URL (used for logging only).

        Returns:
            A single string containing all visible text, space-separated.
        """
        soup = BeautifulSoup(html, "html.parser")

        # Remove non-visible elements
        for tag in soup(["script", "style", "meta", "head"]):
            tag.decompose()

        text = soup.get_text(separator=" ", strip=True)
        return text

    def get_next_page_url(self, html: str, current_url: str) -> str | None:
        """
        Find the URL of the next page from the pagination controls.

        The target website uses a <li class="next"><a href="..."> structure
        for pagination.

        Args:
            html: Raw HTML of the current page.
            current_url: The URL of the current page (used to resolve relative links).

        Returns:
            Absolute URL of the next page, or None if there is no next page.
        """
        soup = BeautifulSoup(html, "html.parser")
        next_li = soup.find("li", class_="next")
        if next_li:
            a_tag = next_li.find("a")
            if a_tag and a_tag.get("href"):
                return urljoin(current_url, a_tag["href"])
        return None

    def get_author_urls(self, html: str, current_url: str) -> list[str]:
        """
        Extract all author detail page URLs from a quotes page.

        Each quote has an "(about)" link pointing to the author's detail page.

        Args:
            html: Raw HTML of the current page.
            current_url: The URL of the current page (used to resolve relative links).

        Returns:
            A list of absolute author page URLs.
        """
        soup = BeautifulSoup(html, "html.parser")
        author_urls = []
        for a_tag in soup.select("small.author + a"):
            href = a_tag.get("href", "")
            if href.startswith("/author/"):
                full_url = urljoin(current_url, href)
                author_urls.append(full_url)
        return author_urls

    def crawl(self) -> dict:
        """
        Crawl all pages of the target website.

        This method performs the following steps:
        1. Iterates through all paginated quote pages (/page/1/, /page/2/, ...).
        2. For each quote page, also crawls linked author detail pages.
        3. Extracts text content from every page visited.
        4. Stores the results in self.pages_data as {url: text}.

        Returns:
            A dictionary mapping each visited URL to its extracted text content.
        """
        current_url = self.base_url

        while current_url:
            html = self.fetch_page(current_url)
            if html is None:
                break

            # Extract and store text for this page
            text = self.extract_text(html, current_url)
            self.pages_data[current_url] = text
            print(f"[Crawler] Stored text for: {current_url} ({len(text)} chars)")

            # Crawl author detail pages linked from this quote page
            author_urls = self.get_author_urls(html, current_url)
            for author_url in author_urls:
                author_html = self.fetch_page(author_url)
                if author_html:
                    author_text = self.extract_text(author_html, author_url)
                    self.pages_data[author_url] = author_text
                    print(f"[Crawler] Stored text for author: {author_url}")

            # Follow pagination to the next page
            current_url = self.get_next_page_url(html, current_url)

        print(f"\n[Crawler] Crawl complete. Total pages visited: {len(self.pages_data)}")
        return self.pages_data
