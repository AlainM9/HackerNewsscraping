import sys

from config import get_keywords, get_output_file
from scraper import get_latest_hiring_thread, get_thread_comments
from parser import extract_offer, filter_offers
from writer import write_csv


def main() -> None:
    keywords = get_keywords()
    output_file = get_output_file()

    print("Fetching latest 'Ask HN: Who is Hiring?' thread...")
    thread = get_latest_hiring_thread()
    thread_id = thread["objectID"]
    thread_date = thread["created_at"][:7] if thread["created_at"] else "unknown"
    print(f"Thread found: '{thread['title']}' (ID: {thread_id}, date: {thread_date})")

    print("Fetching comments (job offers)...")
    raw_hits = get_thread_comments(thread_id)
    total_offers = len(raw_hits)
    print(f"Total offers fetched: {total_offers}")

    offers = [extract_offer(hit) for hit in raw_hits]

    if keywords:
        filtered = filter_offers(offers, keywords)
        print(f"Offers after filtering by keywords {keywords}: {len(filtered)}")
    else:
        filtered = offers
        print("No keywords configured — keeping all offers.")

    rows_written = write_csv(filtered, output_file)
    print(f"Results written to '{output_file}' ({rows_written} total rows, deduplicated).")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)
