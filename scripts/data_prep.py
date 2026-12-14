"""
Step 3 of the pipeline: clean the raw alerts file from constant columns and split every alert into hourly pieces.

Input : downloaded data in csv              (one row per alert)
Output: data/dates_selected_for_analysis.csv  (one row per alert per clock hour, from date_from to date_to)
"""

import pandas as pd


def remove_constant_columns(df):
    """
    Remove columns from the DataFrame that have only one unique value.
    """
    # REVIEW: nunique() ignores NaN, so a column that is completely empty has 0 unique values
    # and is NOT removed. Use `df[col].nunique(dropna=False) <= 1` if you want those dropped too.
    constant_cols = []

    for col in df.columns:
        if df[col].nunique(dropna=False) <= 1:
            constant_cols.append(col)

    df_clean = df.drop(columns=constant_cols)
    return df_clean


def alert_duration_by_hour(df, time_start_col, time_end_col):
    """
    Splits each alert into hourly segments while preserving
    all original columns.

    Example: an alert 13:40–15:10 becomes 3 rows:
        13:00 -> 20 min, 14:00 -> 60 min, 15:00 -> 10 min

    Returns:
        pd.DataFrame: One row per alert per hour, with all
        original columns and an additional duration_minutes column.
    """

    df = df.copy()

    # Converting the start and end time columns to datetime format, handling any errors by coercing them to NaT (Not a Time)
    df[time_start_col] = pd.to_datetime(df[time_start_col], errors="coerce")
    df[time_end_col] = pd.to_datetime(df[time_end_col], errors="coerce")

    # Creating a list to hold the hourly segments of each alert
    hourly_parts = []

    # Iterating through each row in the DataFrame to process each alert
    for idx, row in df.iterrows():

        start = row[time_start_col]
        end = row[time_end_col]

        # Skipping alerts that have NaT in either start or end, or that have end <= start. This is a data quality check.
        if pd.isna(start) or pd.isna(end) or end <= start:
            continue

        # First clock hour the alert touches, e.g. 13:40 -> 13:00
        hour_start = start.floor("h")

        # For each hour that the alert touches, create a new row with the duration of the alert in that hour
        while hour_start < end:

            next_hour = hour_start + pd.Timedelta(hours=1)

            # Part of the alert that falls inside [hour_start, next_hour)
            overlap_start = max(start, hour_start)
            overlap_end = min(end, next_hour)

            minutes = (overlap_end - overlap_start).total_seconds() / 60

            hourly_row = row.copy()

            # Calendar attributes of THIS hour (not of the alert start)
            hourly_row["date_hour"] = hour_start
            hourly_row["date"] = hour_start.date()
            hourly_row["month"] = hour_start.month
            hourly_row["month_name"] = hour_start.strftime("%B")
            hourly_row["weekday"] = hour_start.strftime("%A")
            hourly_row["hour"] = hour_start.hour
            hourly_row["duration_minutes"] = minutes
            
            # Full length of the whole alert, repeated on every hourly row
            hourly_row["total_duration_minutes"] = (end - start).total_seconds() / 60

            # Appending the new row to the list of hourly segments
            hourly_parts.append(hourly_row)

            # Moving to the next hour for the next iteration of the loop
            hour_start = next_hour

    # Creating a new DataFrame from the list of hourly segments and resetting the index
    hourly_df = pd.DataFrame(hourly_parts).reset_index(drop=True)
    return hourly_df


def filter_data_by_date(df, date_from, date_to = None):
    """ Filters a DataFrame by a specified date range.

    The user can define a starting date (date_from) and an optional ending date (date_to).
    If the ending date is not provided, the function uses the latest date available in the dataset.

    The filtered data is saved as a CSV file in the data/ directory and returned as a DataFrame."""

    df = df.copy()
    df["date"] = pd.to_datetime(df["date"])
    
    date_from = pd.to_datetime(date_from)
    if date_to is None:
        date_to = df["date"].max()
    else:
        date_to = pd.to_datetime(date_to)

    df_selected = df[(df["date"].between(date_from, date_to))]

    return df_selected, df_selected.to_csv("data/dates_selected_for_analysis.csv", index = False, encoding="utf-8-sig")


def run_data_prep(input_file="data/airalerts_all.csv", date_from="1 sept 2026", date_to=None):
    """
    Runs the whole preparation step.
    Writes data/dates_selected_for_analysis.csv.
    """
    df = pd.read_csv(input_file)
    df = remove_constant_columns(df)
    df = alert_duration_by_hour(df, "dateTimeStart", "dateTimeEnd")
    filter_data_by_date(df, date_from=date_from, date_to=date_to)
