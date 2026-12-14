"""
Step 2 of the pipeline: first look at the downloaded data.
"""

import pandas as pd


def explore_data(df):
    """
    Explore the given DataFrame and print basic information about it.

    Parameters:
    df (pd.DataFrame): The DataFrame to explore.
    """
    print("DataFrame Shape:", df.shape)
    print("\nDataFrame Info:")
    df.info()
    print("\nFirst 5 rows:\n", df.head())
    print("\nLast 5 rows:\n", df.tail())
    print("\nNumber of unique values in each column:\n", df.nunique())
    print("\nUnique values:")
    df_unique_values(df)


def df_unique_values(df, max_unique=10):
    """
    Print the unique values in a column with up to 10 unique values in the DataFrame.

    Parameters:
    df (pd.DataFrame): The DataFrame to explore.
    max_unique (int): The maximum number of unique values to display for a column.
    """
    for col in df.columns:
        if df[col].nunique() <= max_unique:
            print(f"{col}: {df[col].unique().tolist()}")