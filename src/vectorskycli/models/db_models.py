# models/db_models.py
from datetime import datetime, timezone
from sqlalchemy import create_engine, Column, String, Integer, Float, Boolean, DateTime, text
from sqlalchemy.orm import declarative_base, sessionmaker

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
        db_url = "postgresql+psycopg2://postgres:postgres@localhost:5432/vectorsky"
    else:
        db_url = "sqlite:///flights_warehouse.db"

    engine = create_engine(db_url, echo=False)
    Session = sessionmaker(bind=engine)
    return engine, Session


def init_db(engine) -> bool:
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        Base.metadata.create_all(bind=engine)
        return True
    except Exception as e:
        print(f"Failed to connect: {e}")
        return False
