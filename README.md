# HackerNews Job Scraper

Scrapes the monthly "Ask HN: Who is Hiring?" thread via the Algolia HN API, filters job offers by configurable keywords, and writes the results to a deduplicated CSV file.

## How it works

### User flow

```mermaid
flowchart LR
    U([User]) -->|"1. edit .env\n(keywords, output path)"| ENV[".env"]
    ENV --> RUN
    U -->|"2. python main.py"| RUN["main.py"]
    RUN -->|"3. reads thread + job offers\nfrom Algolia API"| API["Algolia HN API\nhttps://hn.algolia.com"]
    RUN -->|"4. writes filtered results"| CSV["output/jobs.csv"]
    U -->|"5. opens CSV\nin Excel / any tool"| CSV
```

### Technical architecture

```mermaid
flowchart TD
    subgraph config_layer [Configuration]
        ENV2[".env\nKEYWORDS, OUTPUT_FILE"]
        CFG["config.py\nget_keywords()\nget_output_file()"]
        ENV2 --> CFG
    end

    subgraph data_layer [Data fetching — scraper.py]
        S1["get_latest_hiring_thread()\nsearch_by_date + author_whoishiring tag"]
        S2["get_thread_comments(thread_id)\npaginates up to 1000 comments/page"]
        S1 -->|thread_id| S2
    end

    subgraph transform_layer [Parsing & filtering — parser.py]
        P1["extract_offer(hit)\nstrip HTML, split fields"]
        P2["filter_offers(offers, keywords)\ncase-insensitive ANY match"]
        P1 --> P2
    end

    subgraph output_layer [Output — writer.py]
        W["write_csv(offers, filepath)\nread existing CSV, merge by objectID, write"]
        CSV2["output/jobs.csv"]
        W --> CSV2
    end

    CFG --> data_layer
    CFG --> output_layer
    S2 -->|"list of raw Algolia hits"| P1
    P2 -->|"filtered offer dicts"| W

    subgraph external [External]
        HNAPI["Algolia HN API"]
    end

    S1 & S2 <-->|HTTPS GET| HNAPI
```

**Data flow in one sentence:** `config.py` loads settings → `scraper.py` fetches the latest thread and its comments from Algolia → `parser.py` strips HTML, extracts fields, and filters by keywords → `writer.py` merges results into a deduplicated CSV.

## Setup

```bash
git clone <repo-url> hn-job-scraper && cd hn-job-scraper
pip install -r requirements.txt
cp .env.example .env
```

## Usage

```bash
python main.py
```

Console output example:

```
Fetching latest 'Ask HN: Who is Hiring?' thread...
Thread found: 'Ask HN: Who is hiring? (April 2026)' (ID: 47601859, date: 2026-04)
Fetching comments (job offers)...
Total offers fetched: 434
Offers after filtering by keywords ['Python', 'Remote', 'Europe']: 225
Results written to 'output/jobs.csv' (225 total rows, deduplicated).
```

## Configuring keywords

Edit the `KEYWORDS` variable in your `.env` file. Use a comma-separated list (case-insensitive):

```dotenv
KEYWORDS=Python,Remote,Europe
```

An offer matches if **any** keyword appears in its text. Leave `KEYWORDS` empty to keep all offers without filtering.

You can also change the output path:

```dotenv
OUTPUT_FILE=output/jobs.csv
```

## Running tests

```bash
python -m pytest tests/ -v
```

## CSV output format

The file at `output/jobs.csv` contains one row per job offer:

| objectID | company_title | author | date | url | full_text |
|---|---|---|---|---|---|
| 47705982 | Twindo \| Full-time \| Remote | kpdoumbia | 2026-04-09 | https://news.ycombinator.com/item?id=47705982 | Twindo is working on spatial computing... |

- **objectID** — unique Algolia identifier; used for deduplication across runs
- **company_title** — first line of the comment (typically company name and role)
- **author** — HN username of the poster
- **date** — posting date (YYYY-MM-DD)
- **url** — direct link to the HN comment
- **full_text** — full text of the job post (HTML stripped)

Re-running the scraper against the same thread merges new offers and updates existing ones by `objectID`, so the CSV never contains duplicates.

## Project structure

```
hn-job-scraper/
├── scraper.py        # Algolia API calls (thread discovery + comments)
├── parser.py         # Field extraction and keyword filtering
├── writer.py         # CSV writing with objectID deduplication
├── config.py         # .env loading
├── main.py           # Entry point
├── tests/
│   ├── test_parser.py
│   └── test_writer.py
├── output/           # Generated CSV files (gitignored)
├── .env.example
├── requirements.txt
└── README.md
```
