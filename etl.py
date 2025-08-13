import os
from dotenv import load_dotenv
from src.extract.extract_data import extract_data
from src.transform.transform_data import transform_data
from src.load.load_data import save_to_sqlite, upload_to_s3

load_dotenv()

RAW_DATA_PATH = os.path.join("data", "raw")
PROCESSED_DATA_PATH = os.path.join("data", "processed")
DB_PATH = os.path.join("data", "database", os.getenv("DB_NAME", "movies.db"))

def main():
    print("🚀 Starting ETL Pipeline...")

    # 1️⃣ Extract
    print("\n📥 Extracting data...")
    raw_data = extract_data(RAW_DATA_PATH)

    # 2️⃣ Transform
    print("\n🔄 Transforming data...")
    processed_data = transform_data(raw_data)

    # Save processed CSVs locally for verification
    os.makedirs(PROCESSED_DATA_PATH, exist_ok=True)
    for name, df in processed_data.items():
        if df is not None:
            csv_path = os.path.join(PROCESSED_DATA_PATH, f"{name}.csv")
            df.to_csv(csv_path, index=False)
            print(f"💾 Saved processed file: {csv_path}")

    # 3️⃣ Load
    print("\n💾 Loading into SQLite...")
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    save_to_sqlite(processed_data, DB_PATH)

    # Upload processed CSVs to S3
    print("\n☁️ Uploading to S3...")
    for name in processed_data.keys():
        csv_path = os.path.join(PROCESSED_DATA_PATH, f"{name}.csv")
        if os.path.exists(csv_path):
            upload_to_s3(csv_path, f"processed/{name}.csv")

    print("\n✅ ETL Pipeline completed successfully.")

if __name__ == "__main__":
    main()
