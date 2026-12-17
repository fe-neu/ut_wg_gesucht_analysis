import os
from pathlib import Path
from typing import Literal

import pandas as pd
from dotenv import load_dotenv

from ..config import DATA_REF, DATA_REPOSITORY_URL, ENV_FILE, RAW_DATA_DIR
from .schemas import ListingSchema, SeenFrequentSchema, SeenSchema

load_dotenv(ENV_FILE)

def _load_from_repo(file_name: str, cache: Literal["build", "use"] | None = None) -> pd.DataFrame:

    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
    local_file: Path = RAW_DATA_DIR / file_name

    if cache == "use" and local_file.exists(): 
        return pd.read_csv(local_file, dtype=str)

    csv_url: str = f"{DATA_REPOSITORY_URL}/data/{file_name}{DATA_REF}"

    df: pd.DataFrame = pd.read_csv(
        csv_url,
        storage_options={
            "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
            "Accept": "application/vnd.github.raw+json",
        },
        dtype=str
    )

    if cache:
        df.to_csv(local_file, index=False)

    return df


def load_listings_df(cache: Literal["build", "use"] | None = None) -> pd.DataFrame:
    """Load the scraped listings, one row per listing, validated against ListingSchema.

    Downloads data/listings.csv from the scraper repo at DATA_REF, using the
    GITHUB_TOKEN from the .env file.

    Args:
        cache (Literal["build", "use"] | None): None downloads without caching.
            "build" downloads and saves the file to RAW_DATA_DIR. "use" reads
            the cached file, and downloads and saves it first if it is missing.

    Returns:
        pd.DataFrame: The validated listings with parsed dtypes (nullable ints,
            booleans, Europe/Berlin timestamps).

    Raises:
        pandera.errors.SchemaErrors: If the data does not match ListingSchema.
    """
    df = _load_from_repo(file_name="listings.csv", cache=cache)
    df = ListingSchema.validate(df, lazy=True)
    return df


def load_seen_df(cache: Literal["build", "use"] | None = None) -> pd.DataFrame:
    """Load the seen IDs, validated against SeenSchema.

    One row per listing ID per main scraper run: every ID found on the
    results pages, with the run's start time in seen_at.

    Args:
        cache (Literal["build", "use"] | None): See load_listings_df.

    Returns:
        pd.DataFrame: The validated seen IDs.

    Raises:
        pandera.errors.SchemaErrors: If the data does not match SeenSchema.
    """
    df = _load_from_repo(file_name="seen.csv", cache=cache)
    df = SeenSchema.validate(df, lazy=True)
    return df


def load_seen_frequent_df(cache: Literal["build", "use"] | None = None) -> pd.DataFrame:
    """Load the cards seen by the hourly frequent scraper, validated against SeenFrequentSchema.

    One row per card per frequent run: the newest cards in page order, with
    their 1-based position, the run's start time and the raw card age text.

    Args:
        cache (Literal["build", "use"] | None): See load_listings_df.

    Returns:
        pd.DataFrame: The validated frequent-run cards.

    Raises:
        pandera.errors.SchemaErrors: If the data does not match SeenFrequentSchema.
    """
    df = _load_from_repo(file_name="seen_frequent.csv", cache=cache)
    df = SeenFrequentSchema.validate(df, lazy=True)
    return df