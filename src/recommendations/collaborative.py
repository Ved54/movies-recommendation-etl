import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity

def collaborative_filtering(ratings_df, movies_df, user_id, top_n=5):
    """
    User-based collaborative filtering using cosine similarity.
    """
    # Create user-item matrix
    user_movie_matrix = ratings_df.pivot_table(index='userId', columns='movieId', values='rating')
    user_movie_matrix = user_movie_matrix.fillna(0)

    # Compute similarity between users
    similarity = cosine_similarity(user_movie_matrix)
    similarity_df = pd.DataFrame(similarity, index=user_movie_matrix.index, columns=user_movie_matrix.index)

    # Find similar users
    similar_users = similarity_df[user_id].sort_values(ascending=False)[1:]  # exclude self

    # Weighted ratings
    weighted_ratings = pd.Series(dtype=float)
    for sim_user, score in similar_users.items():
        sim_user_ratings = user_movie_matrix.loc[sim_user]
        weighted_ratings = weighted_ratings.add(sim_user_ratings * score, fill_value=0)

    # Remove already watched movies
    watched_movies = ratings_df[ratings_df['userId'] == user_id]['movieId']
    weighted_ratings = weighted_ratings.drop(watched_movies, errors='ignore')

    # Top N recommendations
    top_movies = weighted_ratings.sort_values(ascending=False).head(top_n).index
    return movies_df[movies_df['movieId'].isin(top_movies)][['movieId', 'title']]
