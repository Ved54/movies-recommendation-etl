from src.recommendations.collaborative import collaborative_filtering
from src.recommendations.content_based import content_based_filtering
import pandas as pd

def hybrid_recommendations(ratings_df, movies_df, user_id, liked_movie_title, top_n=5, weight_collab=0.5):
    collab_df = collaborative_filtering(ratings_df, movies_df, user_id, top_n=top_n)
    content_df = content_based_filtering(movies_df, liked_movie_title, top_n=top_n)

    # Merge and score
    collab_df['score'] = weight_collab
    content_df['score'] = 1 - weight_collab

    combined = pd.concat([collab_df, content_df]).groupby(['movieId', 'title'])['score'].sum().reset_index()
    combined = combined.sort_values('score', ascending=False).head(top_n)
    return combined
