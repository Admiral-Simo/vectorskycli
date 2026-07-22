# VectorSky CLI — Production Air Traffic Ingestion Pipeline

A resilient, CLI-driven data ingestion pipeline built in Python that extracts live aircraft telemetry from the OpenSky Network API, validates and transforms unstructured array payloads, and loads them idempotently into a time-series analytical data warehouse (PostgreSQL / SQLite).
## Architecture & Data Flow

```text
OpenSky API  ──────►  httpx + Tenacity  ──────►  Pydantic V2  ──────►  SQLAlchemy ORM  ──────►  PostgreSQL / SQLite
(Live JSON)            (Retries/Backoff)         (Validation)          (Idempotent Inserts)      (Time-Series Warehouse)
                                                                                                        │
                                                                                                        ▼
                                                                                                 Analytical Views
                                                                                               (Metrics & Trajectories)
```

## Tech stack
- Language: Python 3.10+
- Data Validation: Pydantic V2
- Database / ORM: SQLAlchemy, SQLite, PostgreSQL
- Resilience & CLI: httpx, tenacity, click
- Data Analytics: SQL Views (Analytical Modeling)

## Quickstart Guide
1. Setup
```bash
git clone https://github.com/Admiral-Simo/vectorskycli.git
cd vectorskycli

docker compose up --build
```
2. Execution
### 2. Execution

The pipeline executes automatically in the background. You can query the live PostgreSQL data warehouse directly:

```bash
docker compose exec db psql -U postgres -d vectorsky -c "SELECT * FROM dim_country_flight_stats LIMIT 3;"
```

**Output:**
```text
 origin_country  | unique_aircraft_count | total_pings_recorded | avg_speed_kmh
-----------------+-----------------------+----------------------+---------------
 United States   |                  5420 |                18450 |         685.4
 Germany         |                  1120 |                 3890 |         710.2
 United Kingdom  |                   980 |                 2910 |         695.1
```

## Analytical SQL Views
The pipeline creates three analytical views on top of raw telemetry to generate business intelligence:

1. dim_country_flight_stats
Aggregates active aircraft count, ground status ratios, and average flight speeds grouped by country of origin.

2. fact_flight_trajectories
Summarizes velocity ranges, climb/descent profiles, and total tracking intervals for individual flights.

3. fct_active_emergencies
Isolates critical transponder squawk codes in real time:

- 7700 — General Emergency

- 7600 — Radio Failure / Loss of Communication

- 7500 — Unlawful Interference / Hijack
