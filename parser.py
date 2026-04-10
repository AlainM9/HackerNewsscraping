import html
import re


def _strip_html(text: str) -> str:
    """Remove HTML tags and decode HTML entities."""
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def extract_offer(hit: dict) -> dict:
    """Extract structured offer fields from a raw Algolia hit.

    Returns a dict with: objectID, company_title, full_text, author, date, url.
    company_title is the first non-empty line of the comment text.
    """
    raw_text = hit.get("comment_text") or hit.get("story_text") or ""
    full_text = _strip_html(raw_text)

    # First non-empty line is the company/title headline
    lines = [line.strip() for line in full_text.splitlines() if line.strip()]
    # When stripped of HTML, the text may be a single block; split on sentence boundaries too
    if not lines:
        lines = [seg.strip() for seg in full_text.split(".") if seg.strip()]
    company_title = lines[0] if lines else ""

    object_id = hit.get("objectID", "")
    url = f"https://news.ycombinator.com/item?id={object_id}"

    created_at = hit.get("created_at", "")
    if created_at:
        # Keep only the date portion (YYYY-MM-DD)
        created_at = created_at[:10]

    return {
        "objectID": object_id,
        "company_title": company_title,
        "full_text": full_text,
        "author": hit.get("author", ""),
        "date": created_at,
        "url": url,
    }


def filter_offers(offers: list[dict], keywords: list[str]) -> list[dict]:
    """Return only offers whose full_text contains at least one keyword.

    Matching is case-insensitive. If keywords list is empty, all offers are returned.
    """
    if not keywords:
        return offers

    lowered_keywords = [kw.lower() for kw in keywords]

    def matches(offer: dict) -> bool:
        text = offer.get("full_text", "").lower()
        return any(kw in text for kw in lowered_keywords)

    return [offer for offer in offers if matches(offer)]
