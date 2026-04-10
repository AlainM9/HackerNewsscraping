import os
from dotenv import load_dotenv

load_dotenv()


def get_keywords() -> list[str]:
    raw = os.getenv("KEYWORDS", "")
    if not raw.strip():
        return []
    return [kw.strip() for kw in raw.split(",") if kw.strip()]


def get_output_file() -> str:
    return os.getenv("OUTPUT_FILE", "output/jobs.csv")
