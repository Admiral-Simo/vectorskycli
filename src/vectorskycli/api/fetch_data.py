import logging
import httpx
from tenacity import (retry, wait_random_exponential, stop_after_attempt, retry_if_exception_type)


@retry(
    wait=wait_random_exponential(min=2, max=60),
    stop=stop_after_attempt(5),
    retry=retry_if_exception_type((httpx.ConnectError, httpx.HTTPStatusError)),
    before_sleep=lambda retry_state: logging.warning(
        f"Request failed (attempt {retry_state.attempt_number}). "
        f"Retrying in {retry_state.next_action.sleep:.1f}s..."
    ),
    reraise=True,
)
def fetch() -> dict | None:
    url = "https://opensky-network.org/api/states/all"

    logging.info(f"Fetching flight data from {url}...")

    response = httpx.get(url, timeout=30.0)
    response.raise_for_status()

    data = response.json()

    flight_count = len(data.get("states", []))
    logging.info(f"Successfully retrieved {flight_count} active flights.")

    return data
