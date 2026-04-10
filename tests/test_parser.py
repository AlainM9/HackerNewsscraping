import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from parser import extract_offer, filter_offers


SAMPLE_HIT = {
    "objectID": "42000001",
    "author": "acmecorp",
    "created_at": "2024-04-01T10:00:00.000Z",
    "comment_text": (
        "<p>Acme Corp | Remote | Python Engineer</p>"
        "<p>We are looking for a Python developer with 3+ years of experience. "
        "Fully remote, based in Europe preferred. "
        "Stack: Python, Django, PostgreSQL.</p>"
        "<p>Apply at jobs@acme.com</p>"
    ),
}


class TestExtractOffer:
    def test_returns_correct_keys(self):
        offer = extract_offer(SAMPLE_HIT)
        assert set(offer.keys()) == {"objectID", "company_title", "full_text", "author", "date", "url"}

    def test_object_id(self):
        offer = extract_offer(SAMPLE_HIT)
        assert offer["objectID"] == "42000001"

    def test_author(self):
        offer = extract_offer(SAMPLE_HIT)
        assert offer["author"] == "acmecorp"

    def test_date_is_truncated_to_day(self):
        offer = extract_offer(SAMPLE_HIT)
        assert offer["date"] == "2024-04-01"

    def test_url_contains_object_id(self):
        offer = extract_offer(SAMPLE_HIT)
        assert offer["url"] == "https://news.ycombinator.com/item?id=42000001"

    def test_company_title_is_first_line(self):
        offer = extract_offer(SAMPLE_HIT)
        assert "Acme Corp" in offer["company_title"]

    def test_full_text_has_no_html_tags(self):
        offer = extract_offer(SAMPLE_HIT)
        assert "<p>" not in offer["full_text"]
        assert "</p>" not in offer["full_text"]

    def test_html_entities_decoded(self):
        hit = {**SAMPLE_HIT, "comment_text": "<p>Acme &amp; Co | Remote</p>"}
        offer = extract_offer(hit)
        assert "&amp;" not in offer["full_text"]
        assert "&" in offer["full_text"]

    def test_missing_comment_text_returns_empty_strings(self):
        offer = extract_offer({"objectID": "999"})
        assert offer["company_title"] == ""
        assert offer["full_text"] == ""

    def test_empty_created_at_stays_empty(self):
        hit = {**SAMPLE_HIT, "created_at": ""}
        offer = extract_offer(hit)
        assert offer["date"] == ""


class TestFilterOffers:
    def setup_method(self):
        self.offers = [
            {"objectID": "1", "full_text": "Python developer needed, Remote Europe"},
            {"objectID": "2", "full_text": "Java backend engineer, on-site Berlin"},
            {"objectID": "3", "full_text": "Remote Python full-stack position"},
            {"objectID": "4", "full_text": "Go engineer, no remote"},
        ]

    def test_filter_by_single_keyword(self):
        result = filter_offers(self.offers, ["Python"])
        ids = [o["objectID"] for o in result]
        assert "1" in ids
        assert "3" in ids
        assert "2" not in ids
        assert "4" not in ids

    def test_filter_case_insensitive(self):
        result = filter_offers(self.offers, ["python"])
        assert len(result) == 2

    def test_filter_multiple_keywords_any_match(self):
        result = filter_offers(self.offers, ["Java", "Go"])
        ids = [o["objectID"] for o in result]
        assert "2" in ids
        assert "4" in ids
        assert "1" not in ids

    def test_empty_keywords_returns_all(self):
        result = filter_offers(self.offers, [])
        assert len(result) == len(self.offers)

    def test_no_match_returns_empty(self):
        result = filter_offers(self.offers, ["Rust", "Haskell"])
        assert result == []

    def test_keyword_partial_match(self):
        result = filter_offers(self.offers, ["Remote"])
        ids = [o["objectID"] for o in result]
        assert "1" in ids
        assert "3" in ids
        assert "4" in ids  # "no remote" still contains "remote"
