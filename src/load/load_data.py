import sqlite3
import os
import boto3
from dotenv import load_dotenv

load_dotenv()

AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
AWS_REGION = os.getenv("AWS_REGION")
S3_BUCKET_NAME = os.getenv("S3_BUCKET_NAME")
DB_NAME = os.getenv("DB_NAME", "movies.db")

def save_to_sqlite(processed_data, db_path):
    conn = sqlite3.connect(db_path)
    for table_name, df in processed_data.items():
        if df is not None:
            df.to_sql(table_name, conn, if_exists='replace', index=False)
            print(f"✅ Saved table {table_name} to {db_path}")
    conn.close()

def upload_to_s3(file_path, s3_key):
    s3_client = boto3.client(
        's3',
        aws_access_key_id=AWS_ACCESS_KEY_ID,
        aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
        region_name=AWS_REGION
    )
    s3_client.upload_file(file_path, S3_BUCKET_NAME, s3_key)
    print(f"✅ Uploaded {file_path} to s3://{S3_BUCKET_NAME}/{s3_key}")
