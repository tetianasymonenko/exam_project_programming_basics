"""
Step 4 of the pipeline: functions to answer the research questions.

"""

import pandas as pd
from scipy.stats import chisquare


def top_and_bottom(df, numeric_columns=None):
    """
    Prints the top 3 and bottom 3 rows for each column in numeric_columns based on their values.

    Parameters:
    df (pd.DataFrame): The DataFrame to analyze.
    numeric_columns (list): List of column names (strings) to analyze, if not specified (None) - columns with integer/ratio numbers will be identified automatically.
    """
    if numeric_columns is None:
        numeric_columns = df.select_dtypes(include=["number"]).columns.tolist()

    for col in numeric_columns:
        print(f"\nTop-3 rows (highest values) of {col}:\n", df.sort_values(col, ascending=False).head(3))
        print(f"\nBottom-3 rows (lowest values) of {col}:\n", df.sort_values(col, ascending=True).head(3))


def count_per_category(df, group_columns=None):
    """
    Returns the count of observations per category or
    combinations of categories.

    Parameters:
    df (pd.DataFrame): DataFrame to analyze.
    group_columns (list): Column names or lists of column names to analyze.
    """

    if isinstance(group_columns, str):
        group_columns = [group_columns]

    df_grouped = (df.groupby(group_columns).size().reset_index(name="count"))

    if len(group_columns) > 1:
        df_grouped = df_grouped.sort_values(by=[group_columns[0], "count"], ascending=False).reset_index(drop=True)
    else:
        df_grouped = df_grouped.sort_values(by="count", ascending=False).reset_index(drop=True)

    return df_grouped


def sort_calendar_categories(df, sort_columns=None):
    """
    Sorts month_name / weekday columns in calendar order (January..December,
    Monday..Sunday) instead of alphabetical order.
    """

    month_order = [
        "January", "February", "March", "April",
        "May", "June", "July", "August",
        "September", "October", "November", "December"
    ]

    weekday_order = [
        "Monday", "Tuesday", "Wednesday", "Thursday",
        "Friday", "Saturday", "Sunday"
    ]

    df = df.copy()

    # Ordered categoricals sort by the list order above
    if "month_name" in df.columns:
        df["month_name"] = pd.Categorical(
            df["month_name"],
            categories=month_order,
            ordered=True
        )

    if "weekday" in df.columns:
        df["weekday"] = pd.Categorical(
            df["weekday"],
            categories=weekday_order,
            ordered=True
        )

    if sort_columns is None:
        sort_columns = [
            col for col in ["month_name", "weekday"]
            if col in df.columns
        ]

    return df.sort_values(by=sort_columns).reset_index(drop=True)


def filter_by_duration(df, duration_column, min_duration, max_duration=None):
    """
    Filters the DataFrame to include only rows where the specified duration column is greater than min_duration.

    Parameters:
    df (pd.DataFrame): The DataFrame to filter.
    duration_column (str): The name of the column containing duration values.
    min_duration (int or float): The minimum threshold value for filtering.
    max_duration (int or float, optional): The maximum threshold value for filtering.

    Returns:
    pd.DataFrame: A filtered DataFrame with rows where 'duration, min' is between min_duration and max_duration.
    """

    df_filtered = df[df[duration_column] >= min_duration]
    
    if max_duration is not None:
        df_filtered = df_filtered[df_filtered[duration_column] <= max_duration]
        print(f"\nShare of alerts with duration from {min_duration} minutes to {max_duration} minutes: {len(df_filtered) / len(df) * 100:.2f}%")
    else:
        print(f"\nShare of alerts with duration greater than {min_duration} minutes: {len(df_filtered) / len(df) * 100:.2f}%")

    return df_filtered


