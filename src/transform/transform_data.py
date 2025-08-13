import pandas as pd
import numpy as np
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def validate_data_quality(df, table_name):
    """
    Comprehensive data quality validation.
    """
    logger.info(f"🔍 Validating data quality for {table_name}")
    
    # Basic checks
    initial_rows = len(df)
    initial_columns = len(df.columns)
    
    # Check for completely empty rows/columns
    df = df.dropna(how='all')
    df = df.dropna(axis=1, how='all')
    
    # Log data quality metrics
    logger.info(f"📊 {table_name} - Rows: {initial_rows} → {len(df)}, Columns: {initial_columns} → {len(df.columns)}")
    
    return df

def clean_movies_data(movies_df):
    """
    Clean and validate movies data.
    """
    logger.info("🎬 Cleaning movies data...")
    
    # Validate data quality
    movies_df = validate_data_quality(movies_df, "movies")
    
    # Handle missing values
    movies_df['title'] = movies_df['title'].fillna('Unknown Title')
    movies_df['genres'] = movies_df['genres'].fillna('Unknown')
    
    # Remove duplicate movies
    initial_count = len(movies_df)
    movies_df = movies_df.drop_duplicates(subset=['movieId'])
    logger.info(f"🎬 Removed {initial_count - len(movies_df)} duplicate movies")
    
    # Clean titles (remove extra spaces, special characters)
    movies_df['title'] = movies_df['title'].str.strip()
    movies_df['title'] = movies_df['title'].str.replace(r'[^\w\s\-\(\)]', '', regex=True)
    
    # Clean genres (standardize format)
    movies_df['genres'] = movies_df['genres'].str.replace('|', '|').str.strip()
    
    # Remove movies with no genres
    movies_df = movies_df[movies_df['genres'] != '']
    
    logger.info(f"✅ Movies cleaned: {len(movies_df)} movies")
    return movies_df

def clean_ratings_data(ratings_df):
    """
    Clean and validate ratings data.
    """
    logger.info("⭐ Cleaning ratings data...")
    
    # Validate data quality
    ratings_df = validate_data_quality(ratings_df, "ratings")
    
    # Handle missing values
    ratings_df = ratings_df.dropna()
    
    # Validate rating range (should be 0.5 to 5.0)
    initial_count = len(ratings_df)
    ratings_df = ratings_df[(ratings_df['rating'] >= 0.5) & (ratings_df['rating'] <= 5.0)]
    logger.info(f"⭐ Removed {initial_count - len(ratings_df)} invalid ratings")
    
    # Remove duplicate ratings (same user, same movie)
    initial_count = len(ratings_df)
    ratings_df = ratings_df.drop_duplicates(subset=['userId', 'movieId'])
    logger.info(f"⭐ Removed {initial_count - len(ratings_df)} duplicate ratings")
    
    # Remove users with too few ratings (less than 5)
    user_rating_counts = ratings_df['userId'].value_counts()
    valid_users = user_rating_counts[user_rating_counts >= 5].index
    ratings_df = ratings_df[ratings_df['userId'].isin(valid_users)]
    
    # Remove movies with too few ratings (less than 10)
    movie_rating_counts = ratings_df['movieId'].value_counts()
    valid_movies = movie_rating_counts[movie_rating_counts >= 10].index
    ratings_df = ratings_df[ratings_df['movieId'].isin(valid_movies)]
    
    logger.info(f"✅ Ratings cleaned: {len(ratings_df)} ratings from {ratings_df['userId'].nunique()} users for {ratings_df['movieId'].nunique()} movies")
    return ratings_df

def clean_links_data(links_df):
    """
    Clean and validate links data.
    """
    logger.info("🔗 Cleaning links data...")
    
    # Validate data quality
    links_df = validate_data_quality(links_df, "links")
    
    # Handle missing values
    links_df = links_df.dropna(subset=['movieId'])
    
    # Remove duplicates
    initial_count = len(links_df)
    links_df = links_df.drop_duplicates(subset=['movieId'])
    logger.info(f"🔗 Removed {initial_count - len(links_df)} duplicate links")
    
    logger.info(f"✅ Links cleaned: {len(links_df)} links")
    return links_df

def clean_tags_data(tags_df):
    """
    Clean and validate tags data.
    """
    logger.info("🏷️ Cleaning tags data...")
    
    # Validate data quality
    tags_df = validate_data_quality(tags_df, "tags")
    
    # Handle missing values
    tags_df = tags_df.dropna(subset=['movieId', 'tag'])
    
    # Clean tag text
    tags_df['tag'] = tags_df['tag'].str.strip().str.lower()
    
    # Remove empty tags
    tags_df = tags_df[tags_df['tag'] != '']
    
    # Remove duplicate tags for same movie and user
    initial_count = len(tags_df)
    tags_df = tags_df.drop_duplicates(subset=['userId', 'movieId', 'tag'])
    logger.info(f"🏷️ Removed {initial_count - len(tags_df)} duplicate tags")
    
    logger.info(f"✅ Tags cleaned: {len(tags_df)} tags")
    return tags_df

def one_hot_encode_genres(movies_df):
    """
    Enhanced genre encoding with validation.
    """
    logger.info("🎭 Encoding genres...")
    
    # Split genres and create one-hot encoding
    genres_split = movies_df['genres'].str.get_dummies(sep='|')
    
    # Validate genre encoding
    logger.info(f"🎭 Encoded {len(genres_split.columns)} unique genres")
    
    # Combine with original data
    result = pd.concat([movies_df, genres_split], axis=1)
    
    return result

def aggregate_ratings(ratings_df):
    """
    Enhanced rating aggregation with validation.
    """
    logger.info("📊 Aggregating ratings...")
    
    # Group by movie and calculate statistics
    agg_ratings = ratings_df.groupby('movieId').agg(
        avg_rating=('rating', 'mean'),
        rating_count=('rating', 'count'),
        rating_std=('rating', 'std'),
        min_rating=('rating', 'min'),
        max_rating=('rating', 'max')
    ).reset_index()
    
    # Fill NaN values
    agg_ratings['rating_std'] = agg_ratings['rating_std'].fillna(0)
    
    # Add rating confidence (based on number of ratings)
    agg_ratings['rating_confidence'] = np.minimum(agg_ratings['rating_count'] / 100, 1.0)
    
    logger.info(f"📊 Aggregated ratings for {len(agg_ratings)} movies")
    return agg_ratings

def merge_movie_stats(movies_df, ratings_stats):
    """
    Enhanced merge with validation.
    """
    logger.info("🔗 Merging movie statistics...")
    
    # Merge with left join to keep all movies
    merged_df = movies_df.merge(ratings_stats, on='movieId', how='left')
    
    # Fill missing values
    merged_df['avg_rating'] = merged_df['avg_rating'].fillna(0)
    merged_df['rating_count'] = merged_df['rating_count'].fillna(0)
    merged_df['rating_confidence'] = merged_df['rating_confidence'].fillna(0)
    
    logger.info(f"🔗 Merged data: {len(merged_df)} movies with statistics")
    return merged_df

def transform_data(data):
    """
    Enhanced transform pipeline with comprehensive data cleaning.
    """
    logger.info("🔄 Starting enhanced data transformation...")
    
    # Clean all datasets
    cleaned_movies = clean_movies_data(data['movies'])
    cleaned_ratings = clean_ratings_data(data['ratings'])
    cleaned_links = clean_links_data(data['links'])
    cleaned_tags = clean_tags_data(data.get('tags', pd.DataFrame()))
    
    # Transform movies with genre encoding
    movies_with_genres = one_hot_encode_genres(cleaned_movies)
    
    # Aggregate ratings
    ratings_stats = aggregate_ratings(cleaned_ratings)
    
    # Merge movie data with statistics
    movies_with_stats = merge_movie_stats(movies_with_genres, ratings_stats)
    
    # Final data quality check
    logger.info("✅ Final data quality summary:")
    logger.info(f"   - Movies: {len(movies_with_stats)}")
    logger.info(f"   - Ratings: {len(cleaned_ratings)}")
    logger.info(f"   - Links: {len(cleaned_links)}")
    logger.info(f"   - Tags: {len(cleaned_tags)}")
    
    return {
        'movies_processed': movies_with_stats,
        'ratings': cleaned_ratings,
        'links': cleaned_links,
        'tags': cleaned_tags if not cleaned_tags.empty else None
    }
