import time
import random
import psycopg2
from datetime import datetime, timezone
from schemas import SensorReading
from pydantic import ValidationError

def get_db_connection():
    # Connects to the PostgreSQL container via the internal Docker network (host="db")
    return psycopg2.connect(
        dbname="sensor_data",
        user="admin",
        password="securepassword",
        host="db", 
        port="5432"
    )

def init_database_schema():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Instantiate normalized storage
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS atmospheric_readings (
            id SERIAL PRIMARY KEY,
            sensor_id VARCHAR(50) NOT NULL,
            timestamp TIMESTAMP NOT NULL,
            temperature_celsius DOUBLE PRECISION NOT NULL,
            humidity_percent DOUBLE PRECISION NOT NULL
        );
        -- Apply indexing to optimize future time-series queries
        CREATE INDEX IF NOT EXISTS idx_sensor_time ON atmospheric_readings(sensor_id, timestamp DESC);
    """)
    conn.commit()
    cursor.close()
    conn.close()

def simulate_sensor_payload() -> dict:
    # Intentionally inject severe anomalies 10% of the time to test the validation layer
    if random.random() < 0.1:
        temperature = 1500.0  # Physically impossible; triggers validation failure
    else:
        temperature = random.uniform(-10.0, 45.0)

    return {
        "sensor_id": f"STATION_0{random.randint(1, 3)}",
        "timestamp": datetime.now(timezone.utc),
        "temperature_celsius": temperature,
        "humidity_percent": random.uniform(20.0, 80.0)
    }

def run_pipeline():
    init_database_schema()
    conn = get_db_connection()
    cursor = conn.cursor()

    print("ETL Worker active. Commencing continuous data ingestion...")
    try:
        while True:
            raw_payload = simulate_sensor_payload()
            
            try:
                # Validate payload via Pydantic in O(1) time complexity
                clean_data = SensorReading(**raw_payload)

                # Execute secure database insertion
                cursor.execute("""
                    INSERT INTO atmospheric_readings (sensor_id, timestamp, temperature_celsius, humidity_percent)
                    VALUES (%s, %s, %s, %s)
                """, (
                    clean_data.sensor_id,
                    clean_data.timestamp,
                    clean_data.temperature_celsius,
                    clean_data.humidity_percent
                ))
                conn.commit()
                print(f"[SUCCESS] Ingested {clean_data.sensor_id} data at {clean_data.timestamp}")

            except ValidationError as e:
                print(f"[REJECTED] Schema violation detected. Payload dropped.\n{e}")

            # Simulate a strict 2-second polling interval
            time.sleep(2) 
    except KeyboardInterrupt:
        print("Pipeline execution terminated.")
    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    run_pipeline()