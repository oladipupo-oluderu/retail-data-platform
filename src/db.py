# src/db.# src/db.py
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()  # reads .env into environment variables

def source_engine():
    url = (
        f"postgresql+psycopg2://{os.getenv('SOURCE_DB_USER')}:"
        f"{os.getenv('SOURCE_DB_PASSWORD')}@{os.getenv('SOURCE_DB_HOST')}:"
        f"{os.getenv('SOURCE_DB_PORT')}/{os.getenv('SOURCE_DB_NAME')}"
    )
    return create_engine(url, connect_args={"connect_timeout": 10})

if __name__ == "__main__":
    with source_engine().connect() as conn:   # 'with' closes the connection for you
        print(conn.execute(text("select count(*) from shop.customers")).scalar())




from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

def warehouse_engine():
    url = URL.create(
        "postgresql+psycopg2",
        username=os.getenv("WAREHOUSE_DB_USER"),
        password=os.getenv("WAREHOUSE_DB_PASSWORD"),
        host=os.getenv("WAREHOUSE_DB_HOST"),
        port=int(os.getenv("WAREHOUSE_DB_PORT")),
        database=os.getenv("WAREHOUSE_DB_NAME"),
    )
    return create_engine(url, connect_args={"connect_timeout": 10})



