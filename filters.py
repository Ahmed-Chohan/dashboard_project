"""Loading, cleaning and filtering. Works with any CSV."""
from pathlib import Path
import numpy as np
import pandas as pd


def find_csv():
    files = sorted(Path(__file__).parent.glob("data/*.csv"))
    return files[0] if files else None


def clean(df):
    df = df.drop_duplicates().copy()
    # these IDs are codes, not quantities
    df = df.drop(columns=["company"], errors="ignore")
    if "agent" in df:
        df["agent"] = df["agent"].astype("Int64").astype(str).replace("<NA>", "No agent")
    # build one real date column
    parts = ["arrival_date_year", "arrival_date_month", "arrival_date_day_of_month"]
    if set(parts) <= set(df.columns):
        text = df[parts[0]].astype(str) + "-" + df[parts[1]].astype(str) + "-" + df[parts[2]].astype(str)
        df["arrival_date"] = pd.to_datetime(text, format="%Y-%B-%d")
    # fill missing values: median for numbers, "Unknown" for text
    for col in df.columns:
        if df[col].isna().any():
            if pd.api.types.is_numeric_dtype(df[col]):
                df[col] = df[col].fillna(df[col].median())
            elif not pd.api.types.is_datetime64_any_dtype(df[col]):
                df[col] = df[col].fillna("Unknown")
    # remove impossible records
    if "adr" in df:
        df = df[(df["adr"] >= 0) & (df["adr"] < 1000)]
    if {"adults", "children", "babies"} <= set(df.columns):
        df = df[df[["adults", "children", "babies"]].sum(axis=1) > 0]
    return df.reset_index(drop=True)


def column_types(df):
    dates = list(df.select_dtypes("datetime").columns)
    nums = list(df.select_dtypes(np.number).columns)
    cats = [c for c in df.columns if c not in dates + nums]
    return dates, nums, cats


def apply_filters(df, date_col=None, dates=None, cat_col=None, cats=None,
                  num_col=None, num_range=None, multi_col=None, multi=None, search=""):
    mask = pd.Series(True, index=df.index)
    if date_col and dates and len(dates) == 2:
        mask &= df[date_col].between(pd.Timestamp(dates[0]), pd.Timestamp(dates[1]))
    if cats:
        mask &= df[cat_col].astype(str).isin(cats)
    if num_range:
        mask &= df[num_col].between(*num_range)
    if multi:
        mask &= df[multi_col].astype(str).isin(multi)
    if search:
        text = df.select_dtypes(exclude=["number", "datetime"]).astype(str)
        hit = pd.Series(False, index=df.index)
        for col in text:
            hit |= text[col].str.contains(search, case=False, regex=False)
        mask &= hit
    return df[mask]
