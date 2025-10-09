# Movie Data ETL Pipeline & Analytics Dashboard

A data engineering project that demonstrates a complete ETL pipeline for movie data with an interactive analytics dashboard.

## Screenshots

### Dashboard Overview
![Dashboard Overview](screenshots/s1.png)

### Data Analysis
![Data Analysis](screenshots/s2.png)

### User Analytics
![User Analytics](screenshots/s3.png)

### ETL Pipeline Metrics
![ETL Metrics](screenshots/s4.png)

## What This Project Does

This project takes raw movie data from multiple sources, cleans and processes it, then loads it into a database. Finally, it provides an interactive dashboard to explore the data and gain insights.

## Quick Start

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the ETL pipeline:**
   ```bash
   python etl.py
   ```

3. **Launch the dashboard:**
   ```bash
   streamlit run src/dashboard/analytics_app.py
   ```

## Project Structure

```
├── data/                 # Raw and processed data
├── src/
│   ├── extract/         # Data extraction from various sources
│   ├── transform/       # Data cleaning and processing
│   ├── load/           # Database and cloud storage
│   └── dashboard/      # Analytics dashboard
├── etl.py              # Main ETL pipeline
└── requirements.txt    # Python dependencies
```

## Features

### ETL Pipeline
- **Extract**: Pulls data from MovieLens dataset, OMDB API, and user activity logs
- **Transform**: Cleans data, handles missing values, removes duplicates, validates data quality
- **Load**: Stores processed data in SQLite database and uploads to S3

### Analytics Dashboard
- **Overview**: Key metrics and data summaries
- **Movie Analysis**: Genre distribution, rating patterns, top movies
- **Rating Analysis**: User rating behavior and statistics
- **User Analysis**: User activity and engagement metrics
- **Data Quality**: Quality metrics and monitoring
- **ETL Metrics**: Pipeline performance and architecture

## Data Sources

1. **MovieLens Dataset**: Movies, ratings, links, tags
2. **OMDB API**: Additional movie metadata (director, actors, etc.)
3. **User Activity Logs**: Simulated user behavior data

## Technologies Used

- **Python**: Core language
- **Pandas**: Data manipulation
- **SQLite**: Local database
- **AWS S3**: Cloud storage
- **Streamlit**: Dashboard interface
- **Plotly**: Data visualizations

## Data Quality Features

- Validates data ranges and formats
- Removes duplicate records
- Handles missing values
- Filters out invalid data
- Provides quality metrics and monitoring

## Why This Project

This demonstrates real-world data engineering skills:
- Building end-to-end ETL pipelines
- Handling multiple data sources
- Implementing data quality checks
- Creating interactive dashboards
- Production-ready error handling