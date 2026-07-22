CREATE VIEW IF NOT EXISTS dim_country_flight_stats AS
SELECT
    origin_country,
    COUNT(DISTINCT icao24) AS unique_aircraft_count,
    COUNT(*) AS total_pings_recorded,
    ROUND(AVG(velocity * 3.6), 2) AS avg_speed_kmh,
    ROUND(AVG(baro_altitude), 2) AS avg_altitude_meters,
    SUM(CASE WHEN on_ground = 1 THEN 1 ELSE 0 END) AS aircraft_on_ground
FROM flight_states
GROUP BY origin_country
ORDER BY unique_aircraft_count DESC;

CREATE VIEW IF NOT EXISTS fact_flight_trajectories AS
SELECT
    icao24,
    callsign,
    origin_country,
    COUNT(*) AS total_points_tracked,
    MIN(datetime(last_contact, 'unixepoch')) AS first_seen_utc,
    MAX(datetime(last_contact, 'unixepoch')) AS last_seen_utc,
    ROUND(MIN(velocity * 3.6), 1) AS min_speed_kmh,
    ROUND(MAX(velocity * 3.6), 1) AS max_speed_kmh,
    ROUND(AVG(velocity * 3.6), 1) AS avg_speed_kmh,
    MIN(baro_altitude) AS min_altitude_meters,
    MAX(baro_altitude) AS max_altitude_meters,
    (MAX(baro_altitude) - MIN(baro_altitude)) AS total_climb_descent_meters
FROM flight_states
WHERE callsign IS NOT NULL
GROUP BY icao24, callsign, origin_country;

CREATE VIEW IF NOT EXISTS fct_active_emergencies AS
SELECT
    id,
    icao24,
    callsign,
    squawk,
    CASE
        WHEN squawk = '7700' THEN 'General Emergency'
        WHEN squawk = '7600' THEN 'Radio Failure'
        WHEN squawk = '7500' THEN 'Unlawful Interference / Hijack'
        ELSE 'Other'
    END AS emergency_type,
    latitude,
    longitude,
    baro_altitude,
    velocity,
    datetime(last_contact, 'unixepoch') AS emergency_time_utc
FROM flight_states
WHERE squawk IN ('7700', '7600', '7500');
