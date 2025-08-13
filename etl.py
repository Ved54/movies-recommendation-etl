import os
from dotenv import load_dotenv
from src.extract.extract_data import extract_data, validate_extracted_data
from src.transform.transform_data import transform_data
from src.load.load_data import save_to_sqlite, upload_to_s3

load_dotenv()

RAW_DATA_PATH = os.path.join("data", "raw")
PROCESSED_DATA_PATH = os.path.join("data", "processed")
DB_PATH = os.path.join("data", "database", os.getenv("DB_NAME", "movies.db"))

def main():
    print("🚀 Starting Enhanced ETL Pipeline...")
    print("=" * 50)

    # 1️⃣ Extract from Multiple Sources
    print("\n📥 Extracting data from multiple sources...")
    print("-" * 40)
    
    # Get API key from environment (optional)
    api_key = os.getenv("OMDB_API_KEY")
    
    # Extract data from multiple sources
    raw_data = extract_data(RAW_DATA_PATH, api_key)
    
    # Validate extracted data
    validation_results = validate_extracted_data(raw_data)
    
    print(f"\n✅ Extracted {len(raw_data)} data sources:")
    for source, df in raw_data.items():
        if df is not None and not df.empty:
            print(f"   📊 {source}: {len(df)} rows, {len(df.columns)} columns")

    # 2️⃣ Transform with Data Cleaning
    print("\n🔄 Transforming and cleaning data...")
    print("-" * 40)
    
    # Transform only the core MovieLens data for now
    core_data = {k: v for k, v in raw_data.items() if k in ['movies', 'ratings', 'links', 'tags']}
    processed_data = transform_data(core_data)
    
    # Add additional data sources to processed data
    additional_sources = {k: v for k, v in raw_data.items() if k not in ['movies', 'ratings', 'links', 'tags']}
    processed_data.update(additional_sources)

    # Save processed CSVs locally for verification
    os.makedirs(PROCESSED_DATA_PATH, exist_ok=True)
    for name, df in processed_data.items():
        if df is not None and not df.empty:
            csv_path = os.path.join(PROCESSED_DATA_PATH, f"{name}.csv")
            df.to_csv(csv_path, index=False)
            print(f"💾 Saved processed file: {csv_path}")

    # 3️⃣ Load into Database
    print("\n💾 Loading into SQLite database...")
    print("-" * 40)
    
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    save_to_sqlite(processed_data, DB_PATH)

    # 4️⃣ Upload to Cloud Storage
    print("\n☁️ Uploading to S3...")
    print("-" * 40)
    
    for name in processed_data.keys():
        csv_path = os.path.join(PROCESSED_DATA_PATH, f"{name}.csv")
        if os.path.exists(csv_path):
            upload_to_s3(csv_path, f"processed/{name}.csv")

    # 5️⃣ Pipeline Summary
    print("\n" + "=" * 50)
    print("✅ Enhanced ETL Pipeline completed successfully!")
    print("=" * 50)
    
    print("\n📊 Pipeline Summary:")
    print(f"   🔗 Data Sources: {len(raw_data)}")
    print(f"   🗄️ Database Tables: {len(processed_data)}")
    print(f"   📁 Processed Files: {len([f for f in os.listdir(PROCESSED_DATA_PATH) if f.endswith('.csv')])}")
    
    print("\n🎯 Key Improvements:")
    print("   ✅ Comprehensive data cleaning and validation")
    print("   ✅ Multiple data source integration")
    print("   ✅ Enhanced error handling and logging")
    print("   ✅ Data quality metrics and monitoring")

if __name__ == "__main__":
    main()
