# Decoupled Atmospheric Data Pipeline

A fully containerized, microservices-based data engineering pipeline designed to handle continuous time-series data ingestion, strict structural validation, and interactive visualization. 

## Architectural Overview

This architecture is built on a "zero-trust" philosophy for incoming data streams. By decoupling the extraction layer from the storage and serving layers, the system guarantees fault tolerance and prevents malformed data from causing application crashes.

*   **Extraction & Validation (ETL Worker):** A continuous Python daemon simulates IoT sensor telemetry. It utilizes **Pydantic** to enforce rigid data contracts, intercepting and dropping catastrophic anomalies in O(1) time complexity before they reach the database.
*   **Analytical Storage (PostgreSQL):** Validated records are committed to a normalized relational database. The schema implements composite B-Tree indexing on `sensor_id` and `timestamp` to ensure O(log n) retrieval efficiency for heavy time-series queries.
*   **Decoupled Serving (FastAPI):** Direct client-to-database connections are prohibited. A secure backend API handles all database transactions, serving aggregated data as clean JSON payloads via REST endpoints.
*   **Interactive UI (Streamlit):** A state-managed front-end continuously polls the FastAPI endpoints to render real-time telemetry metrics and time-series charts.

## Core Technologies

*   **Infrastructure:** Docker, Docker Compose V2
*   **Data Processing:** Python 3.11, Pydantic
*   **Database:** PostgreSQL 15
*   **Backend:** FastAPI, Uvicorn, psycopg2
*   **Frontend:** Streamlit, Pandas

## Local Deployment

The entire infrastructure is containerized to guarantee cross-platform reproducibility. Ensure Docker Desktop is running on your host machine before executing the deployment commands.

### 1. Clone the Repository
```bash
git clone [https://github.com/tahjib07/sensor-data-pipeline.git](https://github.com/tahjib07/sensor-data-pipeline.git)
cd sensor-data-pipeline
```

### 2. Provision and Launch
Build the isolated network and boot the microservices:
```bash
docker compose up --build
```

### 3. Access the Infrastructure
Once the terminal logs confirm successful ingestion, access the client interfaces:
*   **Interactive Dashboard:** [http://localhost:8501](http://localhost:8501)
*   **API Documentation (Swagger UI):** [http://localhost:8000/docs](http://localhost:8000/docs)

### 4. Graceful Teardown
To halt execution and release system resources without corrupting database state, use `Ctrl+C` in the active terminal, followed by:
```bash
docker compose down
```
