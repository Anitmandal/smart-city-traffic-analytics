
import sys
from pathlib import Path

import pandas as pd
from sqlalchemy import text, inspect

# Get the main project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Add project directory to Python path
sys.path.append(str(BASE_DIR))

from database.db_config import engine


def init_db():
    print("Initializing database schema...")

    schema_path = BASE_DIR / "database" / "schema.sql"

    with open(schema_path, "r", encoding="utf-8") as f:
        sql_script = f.read()

    with engine.connect() as conn:
        for statement in sql_script.split(";"):
            if statement.strip():
                conn.execute(text(statement))
        conn.commit()

    print("Schema initialized.")


def load_data():
    print("Loading data into database...")

    inspector = inspect(engine)

    # Load weather data if its table is empty
    if inspector.has_table("weather_conditions"):
        with engine.connect() as conn:
            count = conn.execute(
                text("SELECT COUNT(*) FROM weather_conditions")
            ).scalar()
    else:
        count = 0

    if count == 0:
        weather_path = BASE_DIR / "data" / "weather_data.csv"
        df_weather = pd.read_csv(weather_path)
        df_weather["timestamp"] = pd.to_datetime(df_weather["timestamp"])
        df_weather.to_sql(
            "weather_conditions", con=engine, if_exists="append", index=False
        )
        print(f"Loaded {len(df_weather)} weather records.")

    # Load traffic data if its table is empty
    with engine.connect() as conn:
        count = conn.execute(
            text("SELECT COUNT(*) FROM traffic_flow")
        ).scalar()

    if count == 0:
        traffic_path = BASE_DIR / "data" / "traffic_data.csv"
        df_traffic = pd.read_csv(traffic_path)
        df_traffic["timestamp"] = pd.to_datetime(df_traffic["timestamp"])
        df_traffic.to_sql(
            "traffic_flow", con=engine, if_exists="append", index=False
        )
        print(f"Loaded {len(df_traffic)} traffic records.")

    # Load accident data if its table is empty
    with engine.connect() as conn:
        count = conn.execute(
            text("SELECT COUNT(*) FROM accident_records")
        ).scalar()

    if count == 0:
        accident_path = BASE_DIR / "data" / "accident_data.csv"
        df_accidents = pd.read_csv(accident_path)
        df_accidents["timestamp"] = pd.to_datetime(df_accidents["timestamp"])
        df_accidents.to_sql(
            "accident_records", con=engine, if_exists="append", index=False
        )
        print(f"Loaded {len(df_accidents)} accident records.")

    print("Data loading completed.")


if __name__ == "__main__":
    init_db()
    load_data()
    print("ETL pipeline completed successfully.")
