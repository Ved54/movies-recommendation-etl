import pandas as pd
import os

def extract_data(raw_data_path):
    """
    Loads MovieLens dataset CSVs from the given path.
    Returns: dict of DataFrames { 'movies': df, 'ratings': df, 'links': df, 'tags': df }
    """
    files = ['movies.csv', 'ratings.csv', 'links.csv', 'tags.csv']
    data = {}
    for file in files:
        file_path = os.path.join(raw_data_path, file)
        if os.path.exists(file_path):
            data[file.split('.')[0]] = pd.read_csv(file_path)
            print(f"✅ Loaded {file} with {len(data[file.split('.')[0]])} rows")
        else:
            print(f"⚠️ File not found: {file}")
    return data
