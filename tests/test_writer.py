import csv
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from writer import write_csv, FIELDNAMES


SAMPLE_OFFERS = [
    {
        "objectID": "1001",
        "company_title": "Acme Corp | Remote | Python",
        "author": "acmecorp",
        "date": "2024-04-01",
        "url": "https://news.ycombinator.com/item?id=1001",
        "full_text": "We are hiring Python developers.",
    },
    {
        "objectID": "1002",
        "company_title": "Beta Inc | On-site | Java",
        "author": "betainc",
        "date": "2024-04-01",
        "url": "https://news.ycombinator.com/item?id=1002",
        "full_text": "Java backend engineer wanted.",
    },
]


class TestWriteCsv:
    def test_creates_file_with_headers(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, "jobs.csv")
            write_csv(SAMPLE_OFFERS, filepath)
            assert os.path.exists(filepath)
            with open(filepath, newline="", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                assert reader.fieldnames == FIELDNAMES

    def test_writes_correct_number_of_rows(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, "jobs.csv")
            count = write_csv(SAMPLE_OFFERS, filepath)
            assert count == 2

    def test_deduplication_same_object_id(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, "jobs.csv")
            write_csv(SAMPLE_OFFERS, filepath)
            # Write again with first offer duplicated
            count = write_csv([SAMPLE_OFFERS[0]], filepath)
            assert count == 2  # still 2 rows, not 3

    def test_deduplication_updates_existing_row(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, "jobs.csv")
            write_csv(SAMPLE_OFFERS, filepath)

            updated = {**SAMPLE_OFFERS[0], "company_title": "Updated Title"}
            write_csv([updated], filepath)

            with open(filepath, newline="", encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
            row_1001 = next(r for r in rows if r["objectID"] == "1001")
            assert row_1001["company_title"] == "Updated Title"

    def test_creates_output_directory_if_missing(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, "subdir", "jobs.csv")
            write_csv(SAMPLE_OFFERS, filepath)
            assert os.path.exists(filepath)

    def test_row_data_matches_offer(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, "jobs.csv")
            write_csv(SAMPLE_OFFERS, filepath)
            with open(filepath, newline="", encoding="utf-8") as f:
                rows = {r["objectID"]: r for r in csv.DictReader(f)}
            assert rows["1001"]["author"] == "acmecorp"
            assert rows["1002"]["company_title"] == "Beta Inc | On-site | Java"

    def test_empty_offers_creates_header_only_file(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, "jobs.csv")
            count = write_csv([], filepath)
            assert count == 0
            with open(filepath, newline="", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                assert reader.fieldnames == FIELDNAMES
                rows = list(reader)
            assert rows == []
