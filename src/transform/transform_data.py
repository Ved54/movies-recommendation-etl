import pandas as pd

def one_hot_encode_genres(movies_df):
    genres_split = movies_df['genres'].str.get_dummies(sep='|')
    return pd.concat([movies_df, genres_split], axis=1)

def aggregate_ratings(ratings_df):
    agg_ratings = ratings_df.groupby('movieId').agg(
        avg_rating=('rating', 'mean'),
        rating_count=('rating', 'count')
    ).reset_index()
    return agg_ratings

def merge_movie_stats(movies_df, ratings_stats):
    return movies_df.merge(ratings_stats, on='movieId', how='left')

def transform_data(data):
    movies_df = one_hot_encode_genres(data['movies'])
    ratings_stats = aggregate_ratings(data['ratings'])
    movies_with_stats = merge_movie_stats(movies_df, ratings_stats)
    return {
        'movies_processed': movies_with_stats,
        'ratings': data['ratings'],
        'links': data['links'],
        'tags': data.get('tags')
    }
