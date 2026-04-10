import httpx

ALGOLIA_BASE = "https://hn.algolia.com/api/v1"


def get_latest_hiring_thread() -> dict:
    """Fetch the most recent 'Ask HN: Who is Hiring?' thread.

    Uses the date-sorted endpoint so the first result is always the newest.
    Returns a dict with 'objectID' and 'created_at'.
    Raises RuntimeError if no thread is found.
    """
    url = f"{ALGOLIA_BASE}/search_by_date"
    params = {
        "query": "Ask HN: Who is hiring?",
        "tags": "ask_hn,author_whoishiring",
        "hitsPerPage": 1,
    }
    response = httpx.get(url, params=params, timeout=15)
    response.raise_for_status()
    data = response.json()

    hits = data.get("hits", [])
    if not hits:
        raise RuntimeError("No 'Who is Hiring?' thread found via Algolia API.")

    hit = hits[0]
    return {
        "objectID": hit["objectID"],
        "created_at": hit.get("created_at", ""),
        "title": hit.get("title", ""),
    }


def get_thread_comments(thread_id: str) -> list[dict]:
    """Fetch all comments (job offers) for a given thread ID.

    Paginates through results using Algolia's page parameter to collect
    all available comments beyond the initial hitsPerPage limit.
    """
    url = f"{ALGOLIA_BASE}/search"
    all_hits: list[dict] = []
    page = 0

    while True:
        params = {
            "tags": f"comment,story_{thread_id}",
            "hitsPerPage": 1000,
            "page": page,
        }
        response = httpx.get(url, params=params, timeout=15)
        response.raise_for_status()
        data = response.json()

        hits = data.get("hits", [])
        all_hits.extend(hits)

        nb_pages = data.get("nbPages", 1)
        if page + 1 >= nb_pages or not hits:
            break
        page += 1

    return all_hits
