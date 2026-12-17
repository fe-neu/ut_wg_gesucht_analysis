"""Configuration of Constants and Global Variables"""

from pathlib import Path

DATA_REPOSITORY_URL: str = "https://api.github.com/repos/fe-neu/ut_wg_scraper/contents"

RAW_DATA_DIR: Path = Path(__file__).resolve().parents[2] / "data" / "raw"