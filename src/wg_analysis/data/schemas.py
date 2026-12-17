"""Schemas for the three CSV files written by the ut_wg_scraper repo.

The column definitions follow the scraper's parsing.py (listings) and storage.py
(seen, seen_frequent). Read the files with pd.read_csv(path, dtype=str) and
validate: the schemas coerce every column, and the parsers below turn the
timestamp, date and True/False text into proper dtypes first. Without
dtype=str, pandas reads plz as float (72074.0) because of a missing value.
"""

from typing import Annotated

import pandas as pd
import pandera.pandas as pa
from pandera.typing.pandas import Series

TZ = "Europe/Berlin"

# Scraper timestamps are ISO 8601 with mixed UTC offsets (+01:00 / +02:00 across
# the DST change), and upload_time sometimes lacks microseconds.
Timestamp = Annotated[pd.DatetimeTZDtype, "us", TZ]


def _to_berlin(series: pd.Series) -> pd.Series:
    return pd.to_datetime(series, utc=True, format="ISO8601").dt.tz_convert(TZ)


class ListingSchema(pa.DataFrameModel):
    """data/listings.csv: one row per scraped listing (parsing.FIELD_PARSER_MAP + id, scraped_at, source)."""

    # Costs in EUR per month (deposit and severance_agreement: one-off)
    sqm: Series[pd.Int64Dtype] = pa.Field(gt=0)
    rent: Series[pd.Int64Dtype] = pa.Field(gt=0)
    utilities_cost: Series[pd.Int64Dtype] = pa.Field(ge=0, nullable=True)
    other_costs: Series[pd.Int64Dtype] = pa.Field(ge=0, nullable=True)
    deposit: Series[pd.Int64Dtype] = pa.Field(ge=0, nullable=True)
    severance_agreement: Series[pd.Int64Dtype] = pa.Field(ge=0, nullable=True)
    available_after: Series[pd.Timestamp]  # calendar date, no time zone

    # Address
    raw_address: Series[str] = pa.Field(nullable=True)
    street_name: Series[str] = pa.Field(nullable=True)
    street_no: Series[str] = pa.Field(nullable=True)
    plz: Series[str] = pa.Field(str_matches=r"^\d{5}$", nullable=True)
    city_part: Series[str] = pa.Field(nullable=True)

    # Flat share
    total_flatmates: Series[pd.Int64Dtype] = pa.Field(ge=1)
    flatmate_age_min: Series[pd.Int64Dtype] = pa.Field(ge=0, nullable=True)
    flatmate_age_max: Series[pd.Int64Dtype] = pa.Field(ge=0, nullable=True)
    pets_present: Series[pd.BooleanDtype] = pa.Field(nullable=True)
    total_flat_size: Series[pd.Int64Dtype] = pa.Field(gt=0, nullable=True)
    smoking_rules: Series[str] = pa.Field(
        isin=["balcony", "not_allowed", "room", "everywhere"], nullable=True
    )
    female_flatmates: Series[pd.Int64Dtype] = pa.Field(ge=0, nullable=True)
    male_flatmates: Series[pd.Int64Dtype] = pa.Field(ge=0, nullable=True)
    looking_for_gender: Series[str] = pa.Field(
        isin=["male", "female", "any"], nullable=True
    )

    # Utilities (raw German labels from the site, e.g. "Altbau", "möbliert")
    building_type: Series[str] = pa.Field(nullable=True)
    # EG/Hochparterre = 0, UG/Keller/Souterrain = -1
    floor: Series[pd.Int64Dtype] = pa.Field(ge=-1, nullable=True)
    floor_raw: Series[str] = pa.Field(nullable=True)
    furnished: Series[str] = pa.Field(nullable=True)
    has_shower: Series[bool]
    has_bathtub: Series[bool]
    internet_speed_raw: Series[str] = pa.Field(nullable=True)
    parking: Series[str] = pa.Field(nullable=True)
    transit_walk_min: Series[pd.Int64Dtype] = pa.Field(ge=0, nullable=True)
    amenities: Series[str] = pa.Field(nullable=True)  # "; "-separated
    has_balcony: Series[bool]
    has_terrace: Series[bool]
    unknown_utilities: Series[str]  # str() of a dict, "{}" when empty

    upload_time: Series[Timestamp]  # estimated from "vor 3 Stunden" etc.
    id: Series[str] = pa.Field(str_matches=r"^\d+$", unique=True)
    scraped_at: Series[Timestamp]
    source: Series[str] = pa.Field(isin=["main", "frequent"])

    @pa.parser("upload_time", "scraped_at")
    @classmethod
    def _parse_timestamps(cls, series: pd.Series) -> pd.Series:
        return _to_berlin(series)

    @pa.parser(
        "pets_present", "has_shower", "has_bathtub", "has_balcony", "has_terrace"
    )
    @classmethod
    def _parse_bools(cls, series: pd.Series) -> pd.Series:
        # Casting the text "False" to bool gives True, so map the text explicitly
        return (
            series.astype("string")
            .map({"True": True, "False": False})
            .astype("boolean")
        )

    @pa.parser("available_after")
    @classmethod
    def _parse_date(cls, series: pd.Series) -> pd.Series:
        return pd.to_datetime(series, format="%Y-%m-%d")

    @pa.dataframe_check
    @classmethod
    def uploaded_before_scraped(cls, df: pd.DataFrame) -> pd.Series:
        return df["upload_time"] <= df["scraped_at"]

    class Config:
        coerce = True
        strict = True


class SeenSchema(pa.DataFrameModel):
    """data/seen.csv: every listing ID on the results pages, once per main run."""

    id: Series[str] = pa.Field(str_matches=r"^\d+$")
    seen_at: Series[Timestamp]  # start time of the run, shared by all its rows

    @pa.parser("seen_at")
    @classmethod
    def _parse_timestamps(cls, series: pd.Series) -> pd.Series:
        return _to_berlin(series)

    class Config:
        coerce = True
        strict = True
        unique = ("id", "seen_at")


class SeenFrequentSchema(pa.DataFrameModel):
    """data/seen_frequent.csv: the newest cards of each hourly frequent run, in page order."""

    id: Series[str] = pa.Field(str_matches=r"^\d+$")
    position: Series[pd.Int64Dtype] = pa.Field(ge=1)  # 1-based, counted across pages
    seen_at: Series[Timestamp]  # start time of the run
    card_age_raw: Series[str] = pa.Field(nullable=True)  # e.g. "19 Min.", "3 Std."

    @pa.parser("seen_at")
    @classmethod
    def _parse_timestamps(cls, series: pd.Series) -> pd.Series:
        return _to_berlin(series)

    class Config:
        coerce = True
        strict = True
        unique = ("seen_at", "position")
