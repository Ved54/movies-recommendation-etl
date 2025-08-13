import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np

DB_PATH = "data/database/movies.db"

@st.cache_data
def load_data():
    """Load all data from the database."""
    conn = sqlite3.connect(DB_PATH)
    
    # Load all tables
    tables = {}
    table_names = ['movies_processed', 'ratings', 'links', 'tags', 'user_activity']
    
    for table in table_names:
        try:
            tables[table] = pd.read_sql(f"SELECT * FROM {table}", conn)
        except:
            st.warning(f"Table {table} not found in database")
    
    conn.close()
    return tables

def main():
    st.set_page_config(page_title="Movie Data Analytics Dashboard", layout="wide")
    
    st.title("🎬 Movie Data Analytics Dashboard")
    st.markdown("**Data Engineering ETL Pipeline Analytics**")
    
    # Load data
    with st.spinner("Loading data..."):
        data = load_data()
    
    # Sidebar for navigation
    st.sidebar.title("📊 Analytics Sections")
    section = st.sidebar.selectbox(
        "Choose Analysis Section",
        ["📈 Overview", "🎭 Movie Analysis", "⭐ Rating Analysis", "👥 User Analysis", "🔗 Data Quality", "📊 ETL Metrics"]
    )
    
    if section == "📈 Overview":
        show_overview(data)
    elif section == "🎭 Movie Analysis":
        show_movie_analysis(data)
    elif section == "⭐ Rating Analysis":
        show_rating_analysis(data)
    elif section == "👥 User Analysis":
        show_user_analysis(data)
    elif section == "🔗 Data Quality":
        show_data_quality(data)
    elif section == "📊 ETL Metrics":
        show_etl_metrics(data)

def show_overview(data):
    """Show overview metrics and summary."""
    st.header("📈 Data Overview")
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if 'movies_processed' in data:
            st.metric("Total Movies", len(data['movies_processed']))
    
    with col2:
        if 'ratings' in data:
            st.metric("Total Ratings", len(data['ratings']))
    
    with col3:
        if 'ratings' in data:
            unique_users = data['ratings']['userId'].nunique()
            st.metric("Unique Users", unique_users)
    
    with col4:
        if 'ratings' in data:
            avg_rating = data['ratings']['rating'].mean()
            st.metric("Average Rating", f"{avg_rating:.2f}/5.0")
    
    # Data source summary
    st.subheader("📊 Data Sources Summary")
    
    source_data = []
    for source, df in data.items():
        if df is not None and not df.empty:
            source_data.append({
                'Source': source,
                'Rows': len(df),
                'Columns': len(df.columns),
                'Size (MB)': round(df.memory_usage(deep=True).sum() / 1024 / 1024, 2)
            })
    
    source_df = pd.DataFrame(source_data)
    st.dataframe(source_df, use_container_width=True)
    
    # Data timeline
    if 'ratings' in data and 'timestamp' in data['ratings'].columns:
        st.subheader("📅 Rating Activity Timeline")
        
        # Convert timestamp to datetime
        ratings_df = data['ratings'].copy()
        ratings_df['date'] = pd.to_datetime(ratings_df['timestamp'], unit='s').dt.date
        
        daily_ratings = ratings_df.groupby('date').size().reset_index(name='count')
        
        fig = px.line(daily_ratings, x='date', y='count', 
                     title='Daily Rating Activity',
                     labels={'count': 'Number of Ratings', 'date': 'Date'})
        st.plotly_chart(fig, use_container_width=True)

def show_movie_analysis(data):
    """Show movie-related analytics."""
    st.header("🎭 Movie Analysis")
    
    if 'movies_processed' not in data:
        st.error("Movie data not available")
        return
    
    movies_df = data['movies_processed']
    
    # Genre analysis
    st.subheader("🎭 Genre Distribution")
    
    # Get genre columns (exclude non-genre columns)
    genre_cols = [col for col in movies_df.columns if col not in 
                  ['movieId', 'title', 'genres', 'avg_rating', 'rating_count', 'rating_std', 'min_rating', 'max_rating', 'rating_confidence']]
    
    if genre_cols:
        genre_counts = movies_df[genre_cols].sum().sort_values(ascending=False)
        
        fig = px.bar(x=genre_counts.index, y=genre_counts.values,
                    title='Movies by Genre',
                    labels={'x': 'Genre', 'y': 'Number of Movies'})
        fig.update_xaxes(tickangle=45)
        st.plotly_chart(fig, use_container_width=True)
    
    # Rating distribution by movie
    if 'avg_rating' in movies_df.columns:
        st.subheader("⭐ Movie Rating Distribution")
        
        fig = px.histogram(movies_df, x='avg_rating', nbins=20,
                          title='Distribution of Average Movie Ratings',
                          labels={'avg_rating': 'Average Rating', 'count': 'Number of Movies'})
        st.plotly_chart(fig, use_container_width=True)
    
    # Top rated movies
    if 'avg_rating' in movies_df.columns and 'rating_count' in movies_df.columns:
        st.subheader("🏆 Top Rated Movies (Min 50 ratings)")
        
        top_movies = movies_df[
            (movies_df['rating_count'] >= 50) & 
            (movies_df['avg_rating'] > 0)
        ].nlargest(10, 'avg_rating')[['title', 'avg_rating', 'rating_count', 'genres']]
        
        st.dataframe(top_movies, use_container_width=True)

def show_rating_analysis(data):
    """Show rating-related analytics."""
    st.header("⭐ Rating Analysis")
    
    if 'ratings' not in data:
        st.error("Rating data not available")
        return
    
    ratings_df = data['ratings']
    
    # Rating distribution
    st.subheader("📊 Rating Distribution")
    
    rating_counts = ratings_df['rating'].value_counts().sort_index()
    
    fig = px.bar(x=rating_counts.index, y=rating_counts.values,
                title='Distribution of User Ratings',
                labels={'x': 'Rating', 'y': 'Number of Ratings'})
    st.plotly_chart(fig, use_container_width=True)
    
    # Rating statistics
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📈 Rating Statistics")
        rating_stats = ratings_df['rating'].describe()
        st.dataframe(rating_stats.to_frame('Value'))
    
    with col2:
        st.subheader("🎯 Rating Insights")
        
        total_ratings = len(ratings_df)
        avg_rating = ratings_df['rating'].mean()
        median_rating = ratings_df['rating'].median()
        
        st.metric("Total Ratings", f"{total_ratings:,}")
        st.metric("Average Rating", f"{avg_rating:.2f}")
        st.metric("Median Rating", f"{median_rating:.2f}")
        
        # Rating patterns
        high_ratings = len(ratings_df[ratings_df['rating'] >= 4.0])
        low_ratings = len(ratings_df[ratings_df['rating'] <= 2.0])
        
        st.metric("High Ratings (4-5)", f"{high_ratings:,} ({(high_ratings/total_ratings)*100:.1f}%)")
        st.metric("Low Ratings (1-2)", f"{low_ratings:,} ({(low_ratings/total_ratings)*100:.1f}%)")

def show_user_analysis(data):
    """Show user-related analytics."""
    st.header("👥 User Analysis")
    
    if 'ratings' not in data:
        st.error("Rating data not available")
        return
    
    ratings_df = data['ratings']
    
    # User activity analysis
    st.subheader("📊 User Activity Distribution")
    
    user_activity = ratings_df.groupby('userId').agg({
        'rating': ['count', 'mean', 'std']
    }).reset_index()
    user_activity.columns = ['userId', 'rating_count', 'avg_rating', 'rating_std']
    
    # Users by number of ratings
    fig = px.histogram(user_activity, x='rating_count', nbins=20,
                      title='Distribution of User Activity (Number of Ratings)',
                      labels={'rating_count': 'Number of Ratings', 'count': 'Number of Users'})
    st.plotly_chart(fig, use_container_width=True)
    
    # User rating patterns
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("👤 User Statistics")
        user_stats = user_activity.describe()
        st.dataframe(user_stats)
    
    with col2:
        st.subheader("🎯 User Insights")
        
        total_users = len(user_activity)
        active_users = len(user_activity[user_activity['rating_count'] >= 10])
        power_users = len(user_activity[user_activity['rating_count'] >= 100])
        
        st.metric("Total Users", f"{total_users:,}")
        st.metric("Active Users (10+ ratings)", f"{active_users:,} ({(active_users/total_users)*100:.1f}%)")
        st.metric("Power Users (100+ ratings)", f"{power_users:,} ({(power_users/total_users)*100:.1f}%)")

def show_data_quality(data):
    """Show data quality metrics."""
    st.header("🔗 Data Quality Analysis")
    
    quality_metrics = []
    
    for source, df in data.items():
        if df is not None and not df.empty:
            metrics = {
                'Source': source,
                'Rows': len(df),
                'Columns': len(df.columns),
                'Missing Values': df.isnull().sum().sum(),
                'Duplicate Rows': df.duplicated().sum(),
                'Memory Usage (MB)': round(df.memory_usage(deep=True).sum() / 1024 / 1024, 2)
            }
            
            # Calculate missing percentage
            total_cells = len(df) * len(df.columns)
            metrics['Missing %'] = f"{(metrics['Missing Values'] / total_cells) * 100:.2f}%" if total_cells > 0 else "0%"
            
            quality_metrics.append(metrics)
    
    quality_df = pd.DataFrame(quality_metrics)
    st.dataframe(quality_df, use_container_width=True)
    
    # Data quality visualization
    if quality_metrics:
        st.subheader("📊 Data Quality Overview")
        
        fig = make_subplots(rows=1, cols=2, 
                           subplot_titles=('Missing Values by Source', 'Data Volume by Source'))
        
        # Missing values
        fig.add_trace(
            go.Bar(x=[m['Source'] for m in quality_metrics], 
                   y=[m['Missing Values'] for m in quality_metrics],
                   name='Missing Values'),
            row=1, col=1
        )
        
        # Data volume
        fig.add_trace(
            go.Bar(x=[m['Source'] for m in quality_metrics], 
                   y=[m['Rows'] for m in quality_metrics],
                   name='Rows'),
            row=1, col=2
        )
        
        fig.update_layout(height=400, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

def show_etl_metrics(data):
    """Show ETL pipeline metrics."""
    st.header("📊 ETL Pipeline Metrics")
    
    # Pipeline summary
    st.subheader("🔄 ETL Pipeline Summary")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Data Sources", len(data))
    
    with col2:
        total_rows = sum(len(df) for df in data.values() if df is not None and not df.empty)
        st.metric("Total Records", f"{total_rows:,}")
    
    with col3:
        total_size = sum(df.memory_usage(deep=True).sum() for df in data.values() if df is not None and not df.empty)
        st.metric("Total Size", f"{total_size / 1024 / 1024:.1f} MB")
    
    # Data processing metrics
    st.subheader("⚙️ Processing Metrics")
    
    processing_data = []
    for source, df in data.items():
        if df is not None and not df.empty:
            processing_data.append({
                'Source': source,
                'Original Rows': len(df),  # In real scenario, this would be from raw data
                'Processed Rows': len(df),
                'Processing Time': '~2s',  # Simulated
                'Status': '✅ Success'
            })
    
    processing_df = pd.DataFrame(processing_data)
    st.dataframe(processing_df, use_container_width=True)
    
    # ETL architecture diagram
    st.subheader("🏗️ ETL Architecture")
    
    st.markdown("""
    ```
    📥 Extract → 🔄 Transform → 💾 Load → 📊 Analytics
    ├── MovieLens Data    ├── Data Cleaning    ├── SQLite DB    ├── Streamlit Dashboard
    ├── OMDB API          ├── Validation       ├── S3 Storage   ├── Plotly Charts
    └── User Activity     ├── Aggregation      └── Data Lake    └── Insights
    ```
    """)

if __name__ == "__main__":
    main()
