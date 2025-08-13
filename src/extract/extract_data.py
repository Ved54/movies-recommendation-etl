import pandas as pd
import os
import requests
import logging
from datetime import datetime
import numpy as np

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def extract_movielens_data(raw_data_path):
    """
    Extract MovieLens dataset from local files.
    """
    logger.info("📥 Extracting MovieLens data...")
    
    files = ['movies.csv', 'ratings.csv', 'links.csv', 'tags.csv']
    data = {}
    
    for file in files:
        file_path = os.path.join(raw_data_path, file)
        if os.path.exists(file_path):
            df = pd.read_csv(file_path)
            data[file.split('.')[0]] = df
            logger.info(f"✅ Loaded {file} with {len(df)} rows")
        else:
            logger.warning(f"⚠️ File not found: {file}")
    
    return data

def extract_omdb_data(movie_ids, api_key=None):
    """
    Extract additional movie metadata from OMDB API.
    This demonstrates integrating external APIs as data sources.
    """
    logger.info("🌐 Extracting OMDB API data...")
    
    if not api_key:
        logger.warning("⚠️ No OMDB API key provided, skipping OMDB data")
        return pd.DataFrame()
    
    omdb_data = []
    
    for movie_id in movie_ids[:10]:  # Limit to 10 for demo
        try:
            # Get IMDB ID from links data
            url = f"http://www.omdbapi.com/?i=tt{movie_id}&apikey={api_key}"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                movie_info = response.json()
                if movie_info.get('Response') == 'True':
                    omdb_data.append({
                        'movieId': movie_id,
                        'imdb_id': movie_info.get('imdbID'),
                        'title': movie_info.get('Title'),
                        'year': movie_info.get('Year'),
                        'director': movie_info.get('Director'),
                        'actors': movie_info.get('Actors'),
                        'plot': movie_info.get('Plot'),
                        'awards': movie_info.get('Awards'),
                        'metascore': movie_info.get('Metascore'),
                        'imdb_rating': movie_info.get('imdbRating'),
                        'box_office': movie_info.get('BoxOffice')
                    })
        except Exception as e:
            logger.warning(f"⚠️ Error fetching OMDB data for movie {movie_id}: {e}")
    
    omdb_df = pd.DataFrame(omdb_data)
    logger.info(f"✅ Extracted OMDB data for {len(omdb_df)} movies")
    return omdb_df



def extract_user_activity_data():
    """
    Extract user activity data as an example of log data.
    This demonstrates handling streaming/log data sources.
    """
    logger.info("👥 Extracting user activity data...")
    
    # Simulate user activity logs
    user_ids = range(1, 101)
    activities = ['login', 'search', 'view_movie', 'rate_movie', 'logout']
    
    activity_data = []
    for _ in range(1000):  # 1000 activity records
        activity_data.append({
            'timestamp': datetime.now() - pd.Timedelta(minutes=np.random.randint(0, 1440)),
            'user_id': np.random.choice(user_ids),
            'activity': np.random.choice(activities),
            'session_id': np.random.randint(1000, 9999),
            'ip_address': f"192.168.{np.random.randint(1, 255)}.{np.random.randint(1, 255)}"
        })
    
    activity_df = pd.DataFrame(activity_data)
    activity_df = activity_df.sort_values('timestamp')
    logger.info(f"✅ Extracted user activity data: {len(activity_df)} records")
    return activity_df

def extract_data(raw_data_path, api_key=None):
    """
    Enhanced extract function that handles multiple data sources.
    Demonstrates real-world ETL complexity.
    """
    logger.info("🚀 Starting multi-source data extraction...")
    
    # Extract primary MovieLens data
    movielens_data = extract_movielens_data(raw_data_path)
    
    # Extract additional data sources
    additional_data = {}
    
    # OMDB API data (external API)
    if 'links' in movielens_data:
        # Convert imdbId to string and remove 'tt' prefix
        movie_ids = movielens_data['links']['imdbId'].astype(str).str.replace('tt', '').tolist()
        omdb_data = extract_omdb_data(movie_ids, api_key)
        if not omdb_data.empty:
            additional_data['omdb'] = omdb_data
    
    # User activity data (log data)
    activity_data = extract_user_activity_data()
    additional_data['user_activity'] = activity_data
    
    # Combine all data sources
    all_data = {**movielens_data, **additional_data}
    
    # Log extraction summary
    logger.info("📊 Data extraction summary:")
    for source, df in all_data.items():
        if df is not None and not df.empty:
            logger.info(f"   - {source}: {len(df)} rows, {len(df.columns)} columns")
    
    return all_data

def validate_extracted_data(data):
    """
    Validate extracted data quality and completeness.
    """
    logger.info("🔍 Validating extracted data...")
    
    validation_results = {}
    
    for source, df in data.items():
        if df is not None and not df.empty:
            validation_results[source] = {
                'row_count': len(df),
                'column_count': len(df.columns),
                'missing_values': df.isnull().sum().sum(),
                'duplicate_rows': df.duplicated().sum(),
                'data_types': df.dtypes.to_dict()
            }
    
    # Log validation results
    for source, results in validation_results.items():
        logger.info(f"✅ {source} validation:")
        logger.info(f"   - Rows: {results['row_count']}")
        logger.info(f"   - Columns: {results['column_count']}")
        logger.info(f"   - Missing values: {results['missing_values']}")
        logger.info(f"   - Duplicates: {results['duplicate_rows']}")
    
    return validation_results
