"""
main.py - Command-Line Interface for XJCO3011 Coursework 2 Search Engine

Usage:
    python main.py

Available commands inside the shell:
    build           Crawl the website, build the inverted index, and save it.
    load            Load a previously saved index from disk.
    print <word>    Print the inverted index entry for <word>.
    find <query>    Find all pages containing every word in <query>.
    help            Show this help message.
    exit / quit     Exit the program.
"""

import sys
import os

# Allow imports from the src/ directory regardless of working directory
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from crawler import Crawler
from indexer import Indexer
from search import SearchEngine


HELP_TEXT = """
Available commands:
  build              Crawl the website, build the index, and save it to disk.
  load               Load a previously saved index from disk.
  print <word>       Print the inverted index entry for a single word.
  find <query>       Find pages containing all words in the query.
  help               Show this help message.
  exit / quit        Exit the search engine.
"""


def run_build(indexer: Indexer) -> None:
    """Execute the build command: crawl, index, and save."""
    print("\n[Main] Starting crawl. This will take several minutes due to the")
    print("[Main] 6-second politeness window between requests.\n")

    crawler = Crawler()
    pages_data = crawler.crawl()

    if not pages_data:
        print("[Main] No pages were crawled. Please check your network connection.")
        return

    indexer.build_index(pages_data)
    indexer.save()
    print("[Main] Build complete.\n")


def run_load(indexer: Indexer) -> None:
    """Execute the load command: load index from disk."""
    indexer.load()


def run_print(search_engine: SearchEngine, args: str) -> None:
    """Execute the print command."""
    word = args.strip()
    if not word:
        print("[Main] Usage: print <word>")
        return
    # print is a single-word command; take only the first token
    first_word = word.split()[0]
    if len(word.split()) > 1:
        print(
            f'[Main] "print" accepts a single word. '
            f'Showing results for "{first_word}".'
        )
    search_engine.print_word(first_word)


def run_find(search_engine: SearchEngine, args: str) -> None:
    """Execute the find command."""
    query = args.strip()
    if not query:
        print("[Main] Usage: find <query>")
        return
    search_engine.find(query)


def main() -> None:
    """Entry point: start the interactive command-line shell."""
    indexer = Indexer()
    search_engine = SearchEngine(indexer)

    print("=" * 60)
    print("  XJCO3011 Search Engine Tool")
    print("  Target: https://quotes.toscrape.com/")
    print("=" * 60)
    print(HELP_TEXT)

    while True:
        try:
            raw_input = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n[Main] Exiting. Goodbye!")
            break

        if not raw_input:
            continue

        # Split into command and optional arguments
        parts = raw_input.split(maxsplit=1)
        command = parts[0].lower()
        args = parts[1] if len(parts) > 1 else ""

        if command in ("exit", "quit"):
            print("[Main] Exiting. Goodbye!")
            break

        elif command == "help":
            print(HELP_TEXT)

        elif command == "build":
            run_build(indexer)

        elif command == "load":
            run_load(indexer)

        elif command == "print":
            run_print(search_engine, args)

        elif command == "find":
            run_find(search_engine, args)

        else:
            print(
                f'[Main] Unknown command: "{command}". '
                'Type "help" for a list of available commands.'
            )


if __name__ == "__main__":
    main()
