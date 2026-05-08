# XJCO3011 Coursework 2: Search Engine Tool

A command-line search engine that crawls [quotes.toscrape.com](https://quotes.toscrape.com/), builds an inverted index, and supports full-text search queries.

---

## Project Overview

This tool demonstrates the core components of a search engine:

1. **Crawler** (`src/crawler.py`) — Traverses all pages of the target website, observing a 6-second politeness window between requests.
2. **Indexer** (`src/indexer.py`) — Builds an inverted index that records, for every word, the pages it appears in along with its frequency and character positions.
3. **Search Engine** (`src/search.py`) — Implements `print` (show index entry for a word) and `find` (AND-query across multiple words, ranked by frequency).
4. **CLI** (`src/main.py`) — An interactive shell that exposes all four required commands.

---

## Project Structure

```
search_engine/
├── src/
│   ├── __init__.py
│   ├── crawler.py
│   ├── indexer.py
│   ├── search.py
│   └── main.py
├── tests/
│   ├── __init__.py
│   ├── test_crawler.py
│   ├── test_indexer.py
│   └── test_search.py
├── data/
│   └── index.json          # Generated after running 'build'
├── requirements.txt
└── README.md
```

---

## Installation & Setup

### Prerequisites

- Python 3.10 or higher
- Miniconda (recommended) or any Python virtual environment manager

### Steps

```bash
# 1. Create and activate a Conda environment
conda create -n search_engine python=3.10 -y
conda activate search_engine

# 2. Navigate to the project root
cd path/to/search_engine

# 3. Install dependencies
pip install -r requirements.txt
```

---

## Usage

Start the interactive shell from the `src/` directory:

```bash
cd src
python main.py
```

### Available Commands

| Command | Description | Example |
|---|---|---|
| `build` | Crawl the website, build the index, and save it to `data/index.json`. | `> build` |
| `load` | Load a previously saved index from `data/index.json`. | `> load` |
| `print <word>` | Print the inverted index entry for a single word. | `> print nonsense` |
| `find <query>` | Find all pages containing every word in the query (AND logic). | `> find good friends` |
| `help` | Display the help message. | `> help` |
| `exit` | Exit the program. | `> exit` |

### Example Session

```
> build
[Crawler] Fetching: https://quotes.toscrape.com/
[Crawler] Waiting 6s (politeness window)...
...
[Indexer] Index built: 1842 unique words across 110 pages.
[Indexer] Index saved to 'data/index.json' (512.3 KB).

> print indifference
Inverted index for "indifference":
  Found in 1 page(s):

  [1] https://quotes.toscrape.com/page/2/
       frequency: 4, positions: [235, 290, 345, 400]

> find good friends
[Search] Found 1 page(s) containing "good friends":

  [1] https://quotes.toscrape.com/page/2/
       frequencies — "good": 1, "friends": 1
```

---

## Testing

Run the full test suite from the project root:

```bash
pytest tests/ -v
```

Run with coverage report (requires `pytest-cov`):

```bash
pip install pytest-cov
pytest tests/ --cov=src --cov-report=term-missing
```

### Testing Strategy

- **`test_crawler.py`** — Uses mock HTTP responses (`unittest.mock`) to test text extraction, pagination detection, and author URL extraction without making real network requests.
- **`test_indexer.py`** — Tests tokenisation edge cases (punctuation, case, numbers), index construction correctness (frequency counts, positions), and save/load round-trips using temporary files.
- **`test_search.py`** — Uses a hand-crafted index to verify single-word queries, multi-word AND intersection, ranking by frequency, edge cases (empty query, missing word, duplicate words), and guard behaviour when no index is loaded.

---

## Dependencies

| Package | Version | Purpose |
|---|---|---|
| `requests` | >= 2.31.0 | HTTP requests for web crawling |
| `beautifulsoup4` | >= 4.12.0 | HTML parsing |
| `pytest` | >= 7.0.0 | Unit testing framework |

Install all dependencies with:

```bash
pip install -r requirements.txt
```
