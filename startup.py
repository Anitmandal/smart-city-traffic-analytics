
from sqlalchemy import inspect, text

from database.db_config import engine
from etl.pipeline import init_db, load_data


def setup_database():
    inspector = inspect(engine)

    if not inspector.has_table("traffic_flow"):
        init_db()

    with engine.connect() as conn:
        result = conn.execute(
            text("SELECT COUNT(*) FROM traffic_flow")
        ).scalar()

    if result == 0:
        load_data()


if __name__ == "__main__":
    setup_database()
