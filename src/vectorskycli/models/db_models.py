# models/db_models.py
from datetime import datetime, timezone
from sqlalchemy import create_engine, Column, String, Integer, Float, Boolean, DateTime, text
from sqlalchemy.orm import declarative_base, sessionmaker
import os

Base = declarative_base()

class FlightStateDB(Base):
    __tablename__ = "flight_states"

    # Auto-incrementing ID for every distinct telemetry ping
    id = Column(Integer, primary_key=True, autoincrement=True)

    # Flight attributes
    icao24 = Column(String, nullable=False, index=True)
    callsign = Column(String, nullable=True)
    origin_country = Column(String, nullable=False)
    time_position = Column(Integer, nullable=True)
    last_contact = Column(Integer, nullable=False, index=True)
    longitude = Column(Float, nullable=True)
    latitude = Column(Float, nullable=True)
    baro_altitude = Column(Float, nullable=True)
    on_ground = Column(Boolean, nullable=False)
    velocity = Column(Float, nullable=True)
    true_track = Column(Float, nullable=True)
    vertical_rate = Column(Float, nullable=True)
    geo_altitude = Column(Float, nullable=True)
    squawk = Column(String, nullable=True)

    # Time-series metadata
    ingested_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)


def get_engine_and_session(destination: str):
    if destination == "postgres":
        # Docker container name is 'db', local fallback is 'localhost'
        host = os.getenv("POSTGRES_HOST", "localhost")
        password = os.getenv("POSTGRES_PASSWORD", "postgrespassword")
        user = os.getenv("POSTGRES_USER", "postgres")
        db_name = os.getenv("POSTGRES_DB", "vectorsky")

        db_url = f"postgresql+psycopg2://{user}:{password}@{host}:5432/{db_name}"
    else:
        db_url = "sqlite:///flights_warehouse.db"

    engine = create_engine(db_url, echo=False)
    Session = sessionmaker(bind=engine)
    return engine, Session

def init_views(engine):
    """Executes views.sql located at the project root."""
    views_path = os.path.join(os.path.dirname(__file__), "..", "views.sql")

    if os.path.exists(views_path):
        try:
            with open(views_path, "r") as f:
                sql_script = f.read()

            with engine.connect() as conn:
                # Execute individual SQL statements split by semicolon
                for statement in sql_script.split(";"):
                    stmt = statement.strip()
                    if stmt:
                        conn.execute(text(stmt))
                conn.commit()
            print("Successfully initialized analytical views from views.sql.")
        except Exception as e:
            print(f"Failed to initialize views: {e}")

def init_db(engine) -> bool:
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        Base.metadata.create_all(bind=engine)

        # Initialize SQL analytical views
        init_views(engine)
        return True
    except Exception as e:
        print(f"Failed to connect: {e}")
        return False
