"""
Step 1 of the pipeline: download the raw alerts.

Input : URL of a JSON file with alerts
Output: CSV file with the same data (main.py saves it as data/airalerts_all.csv)
"""

import pandas as pd


def load_data (path, output_file = "data_downloaded.csv"):
    """
    Download data from a given path and save it to a specified output file.

    Parameters:
    path (str): The path to download the data from.
    output_file (str): The path to the output file where the data will be saved.
    """

    df = pd.read_json(path)
    df.to_csv(output_file, index=False, encoding="utf-8-sig")
