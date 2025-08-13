import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

import streamlit as st
import sqlite3
import pandas as pd
import requests
import plotly.express as px
from dotenv import load_dotenv

from src.recommendations.collaborative import collaborative_filtering
from src.recommendations.content_based import content_based_filtering
from src.recommendations.hybrid import hybrid_recommendations

# Load environment variables
load_dotenv()

DB_PATH = "data/database/movies.db"
TMDB_API_KEY = os.getenv("TMDB_API_KEY")

@st.cache_data
def load_data():
    conn = sqlite3.connect(DB_PATH)
    movies_df = pd.read_sql("SELECT * FROM movies_processed", conn)
    ratings_df = pd.read_sql("SELECT * FROM ratings", conn)
    links_df = pd.read_sql("SELECT * FROM links", conn)
    conn.close()
    return movies_df, ratings_df, links_df

def get_movie_poster(tmdb_id):
    if not TMDB_API_KEY or pd.isna(tmdb_id):
        return None
    url = f"https://api.themoviedb.org/3/movie/{int(tmdb_id)}?api_key={TMDB_API_KEY}"
    try:
        resp = requests.get(url)
        data = resp.json()
        if 'poster_path' in data and data['poster_path']:
            return f"https://image.tmdb.org/t/p/w500{data['poster_path']}"
    except:
        pass
    return None

def recommendations_page(movies_df, ratings_df, links_df):
    st.header("🎬 Movie Recommendations")
    user_ids = ratings_df['userId'].unique()
    user_id = st.sidebar.selectbox("Select User ID", user_ids)
    liked_movie = st.sidebar.selectbox("Select a liked movie", movies_df['title'].head(50))
    top_n = st.sidebar.slider("Number of Recommendations", 1, 20, 5)
    option = st.sidebar.radio("Recommendation Type", ("Collaborative", "Content-Based", "Hybrid"))

    if option == "Collaborative":
        recs = collaborative_filtering(ratings_df, movies_df, user_id, top_n)
    elif option == "Content-Based":
        recs = content_based_filtering(movies_df, liked_movie, top_n)
    else:
        recs = hybrid_recommendations(ratings_df, movies_df, user_id, liked_movie, top_n)

    st.subheader(f"{option} Recommendations")
    cols = st.columns(5)
    for idx, row in recs.iterrows():
        tmdb_id = links_df[links_df['movieId'] == row['movieId']]['tmdbId'].values[0]
        poster_url = get_movie_poster(tmdb_id)
        with cols[idx % 5]:
            if poster_url:
                st.image(poster_url, caption=row['title'], use_column_width=True)
            else:
                st.write(row['title'])

def analytics_page(movies_df, ratings_df):
    st.header("📊 Movie Analytics")

    # Genre distribution
    genre_cols = movies_df.columns.difference(['movieId', 'title', 'genres', 'avg_rating', 'rating_count'])
    genre_sums = movies_df[genre_cols].sum().sort_values(ascending=False)
    fig_genre = px.bar(
        x=genre_sums.index, y=genre_sums.values,
        labels={'x': 'Genre', 'y': 'Count'},
        title="Genre Distribution"
    )
    st.plotly_chart(fig_genre, use_container_width=True)

    # Top N popular movies
    top_movies = movies_df.sort_values('rating_count', ascending=False).head(10)
    fig_top = px.bar(
        top_movies, x='title', y='rating_count',
        title="Top 10 Most Rated Movies"
    )
    st.plotly_chart(fig_top, use_container_width=True)

    # Ratings histogram
    fig_hist = px.histogram(
        ratings_df, x='rating', nbins=10,
        title="Rating Distribution"
    )
    st.plotly_chart(fig_hist, use_container_width=True)

def main():
    st.set_page_config(page_title="Movie Recommendation System", layout="wide")
    st.title("🍿 Movie Recommendation & Analytics Dashboard")

    movies_df, ratings_df, links_df = load_data()

    page = st.sidebar.radio("Navigate", ["Recommendations", "Analytics"])
    if page == "Recommendations":
        recommendations_page(movies_df, ratings_df, links_df)
    else:
        analytics_page(movies_df, ratings_df)

if __name__ == "__main__":
    main()
