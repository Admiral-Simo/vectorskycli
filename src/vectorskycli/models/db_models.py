# models/db_models.py
import logging
from sqlalchemy import create_engine, Column, String, Integer, Float, Boolean, text
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.exc import OperationalError

Base = declarative_base()

class FlightStateDB(Base):
    __tablename__ = "flight_states"

    icao24 = Column(String, primary_key=True)
    callsign = Column(String, nullable=True)
    origin_country = Column(String, nullable=False)
    time_position = Column(Integer, nullable=True)
    last_contact = Column(Integer, nullable=False)
    longitude = Column(Float, nullable=True)
    latitude = Column(Float, nullable=True)
    baro_altitude = Column(Float, nullable=True)
    on_ground = Column(Boolean, nullable=False)
    velocity = Column(Float, nullable=True)
    true_track = Column(Float, nullable=True)
    vertical_rate = Column(Float, nullable=True)
    geo_altitude = Column(Float, nullable=True)
    squawk = Column(String, nullable=True)


def get_engine_and_session(destination: str):
    """Returns an engine and sessionmaker based on the requested target."""
    if destination == "postgres":
        # Adjust credentials according to your Postgres setup
        db_url = "postgresql+psycopg2://postgres:postgres@localhost:5432/vectorsky"
    else:
        db_url = "sqlite:///flights.db"

    engine = create_engine(db_url, echo=False)
    Session = sessionmaker(bind=engine)
    return engine, Session


def init_db(engine) -> bool:
    """Verifies DB connection and initializes tables safely."""
    try:
        # Test connection first
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))

        # Create tables if connection succeeds
        Base.metadata.create_all(bind=engine)
        return True
    except OperationalError as e:
        logging.error(f"Failed to connect to database: {e}")
        return False
