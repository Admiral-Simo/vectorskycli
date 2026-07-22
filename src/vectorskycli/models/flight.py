from pydantic import BaseModel
from typing import Any


class FlightState(BaseModel):
    icao24: str
    callsign: str | None
    origin_country: str
    time_position: int | None
    last_contact: int
    longitude: float | None
    latitude: float | None
    baro_altitude: float | None
    on_ground: bool
    velocity: float | None
    true_track: float | None
    vertical_rate: float | None
    geo_altitude: float | None
    squawk: str | None

    @classmethod
    def from_api_array(cls, raw: list[Any]) -> "FlightState":
        """Converts the raw positional array from OpenSky
        into a structured Pydantic object."""
        return cls(
            icao24=raw[0],
            callsign=raw[1].strip() if raw[1] else None,  # OpenSky adds trailing spaces to callsigns
            origin_country=raw[2],
            time_position=raw[3],
            last_contact=raw[4],
            longitude=raw[5],
            latitude=raw[6],
            baro_altitude=raw[7],
            on_ground=raw[8],
            velocity=raw[9],
            true_track=raw[10],
            vertical_rate=raw[11],
            geo_altitude=raw[13],  # Index 12 is sensor IDs (we skip it)
            squawk=raw[14] if len(raw) > 14 else None
        )


class OpenSkyResponse(BaseModel):
    time: int
    states: list[FlightState]
