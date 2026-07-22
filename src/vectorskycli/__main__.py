import logging
import sys
import click
from datetime import datetime, timezone
from time import sleep

from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlalchemy.dialects.postgresql import insert as pg_insert

from .api.fetch_data import fetch
from .models.flight import FlightState
from .models.db_models import get_engine_and_session, init_db, FlightStateDB


@click.command()
@click.option('--destination', default='sqlite', help='sqlite or postgres')
def main(destination: str) -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

    engine, SessionLocal = get_engine_and_session(destination)

    if not init_db(engine):
        logging.critical("Database unreachable. Aborting.")
        sys.exit(1)

    while True:
        raw_data = fetch()

        if raw_data:
            pydantic_flights = [FlightState.from_api_array(s) for s in raw_data.get("states", [])]

            # Inject timestamp metadata into records
            now_utc = datetime.now(timezone.utc)
            records = []
            for flight in pydantic_flights:
                data = flight.model_dump()
                data["ingested_at"] = now_utc
                records.append(data)

            if records:
                with SessionLocal() as db:
                    insert_fn = pg_insert if destination == "postgres" else sqlite_insert
                    stmt = insert_fn(FlightStateDB).values(records)

                    # Append-only / Idempotent: Ignore if duplicate (icao24, last_contact) ping already stored
                    append_stmt = stmt.on_conflict_do_nothing()

                    db.execute(append_stmt)
                    db.commit()

                logging.info(f"Successfully appended {len(records)} trajectory pings to {destination}.")

        sleep(120)


if __name__ == "__main__":
    main()
