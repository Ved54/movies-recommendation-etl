import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity

def content_based_filtering(movies_df, liked_movie_title, top_n=5):
    """
    Recommend movies based on genre similarity to a liked movie.
    """
    genre_cols = movies_df.columns.difference(['movieId', 'title', 'genres', 'avg_rating', 'rating_count'])
    genre_matrix = movies_df[genre_cols]

    cosine_sim = cosine_similarity(genre_matrix)
    sim_df = pd.DataFrame(cosine_sim, index=movies_df['title'], columns=movies_df['title'])

    if liked_movie_title not in sim_df.index:
        return pd.DataFrame(columns=['movieId', 'title'])

    similar_movies = sim_df[liked_movie_title].sort_values(ascending=False)[1:top_n+1]
    return movies_df[movies_df['title'].isin(similar_movies.index)][['movieId', 'title']]
