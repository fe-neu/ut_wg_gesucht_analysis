"""Configuration of Constants and Global Variables"""

from pathlib import Path

DATA_REPOSITORY_URL: str = "https://api.github.com/repos/fe-neu/ut_wg_scraper/contents" # API URL for downloading Data
DATA_REF: str = "?ref=main" # Reference of the Commit or Branch from which to pull Data

PROJECT_ROOT: Path = Path(__file__).resolve().parents[2]
ENV_FILE: Path = PROJECT_ROOT / ".env"  # holds GITHUB_TOKEN, see .env.example

RAW_DATA_DIR: Path = PROJECT_ROOT / "data" / "raw"