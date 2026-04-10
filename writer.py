import csv
import os

FIELDNAMES = ["objectID", "company_title", "author", "date", "url", "full_text"]


def _read_existing(filepath: str) -> dict[str, dict]:
    """Load existing CSV rows into a dict keyed by objectID."""
    existing: dict[str, dict] = {}
    if not os.path.exists(filepath):
        return existing
    with open(filepath, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            oid = row.get("objectID", "")
            if oid:
                existing[oid] = row
    return existing


def write_csv(offers: list[dict], filepath: str) -> int:
    """Write offers to CSV, deduplicating by objectID against any existing file.

    Returns the total number of rows written.
    """
    os.makedirs(os.path.dirname(filepath) or ".", exist_ok=True)

    existing = _read_existing(filepath)

    for offer in offers:
        oid = offer.get("objectID", "")
        if oid:
            existing[oid] = offer

    rows = list(existing.values())

    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)

    return len(rows)
