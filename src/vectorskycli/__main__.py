import logging
import sys
import click

# Dialect-specific upserts
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlalchemy.dialects.postgresql import insert as pg_insert

from .api.fetch_data import fetch
from .models.flight import FlightState
from .models.db_models import get_engine_and_session, init_db, FlightStateDB


@click.command()
@click.option(
    '--destination',
    type=click.Choice(['sqlite', 'postgres'], case_sensitive=False),
    default='sqlite',
    help='Destination database target (default: sqlite)'
)
def main(destination: str) -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s"
    )

    logging.info(f"Target destination set to: {destination}")

    # 1. Initialize engine and sessionmaker
    engine, SessionLocal = get_engine_and_session(destination)

    # 2. Test DB connection & initialize tables
    if not init_db(engine):
        logging.critical(f"Could not reach {destination} database. Aborting ingestion.")
        sys.exit(1)

    # 3. Fetch data from API
    raw_data = fetch()

    if raw_data:
        pydantic_flights: list[FlightState] = [
            FlightState.from_api_array(s) for s in raw_data.get("states", [])
        ]

        logging.info(f"Parsed {len(pydantic_flights)} flights into Pydantic models.")
        records = [flight.model_dump() for flight in pydantic_flights]

        if records:
            with SessionLocal() as db:
                # 4. Choose dialect-specific upsert statement
                insert_fn = pg_insert if destination == "postgres" else sqlite_insert
                stmt = insert_fn(FlightStateDB).values(records)

                # Both SQLite & Postgres support on_conflict_do_update
                upsert_stmt = stmt.on_conflict_do_update(
                    index_elements=['icao24'],
                    set_={
                        col.name: col
                        for col in stmt.excluded
                        if col.name != 'icao24'
                    }
                )

                db.execute(upsert_stmt)
                db.commit()

            logging.info(f"Successfully updated/inserted flight records in {destination}.")


if __name__ == "__main__":
    main()
