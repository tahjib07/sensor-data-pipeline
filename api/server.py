from fastapi import FastAPI, HTTPException
import psycopg2
from psycopg2.extras import RealDictCursor

app = FastAPI(title="Atmospheric Sensor API")

def get_db_connection():
    try:
        # Connects to the database container via the Docker network
        return psycopg2.connect(
            dbname="sensor_data", 
            user="admin", 
            password="securepassword", 
            host="db",
            port="5432"
        )
    except psycopg2.OperationalError:
        raise HTTPException(status_code=503, detail="Database connection unavailable.")

@app.get("/api/v1/sensors/{sensor_id}/history")
def get_sensor_history(sensor_id: str, limit: int = 20):
    conn = get_db_connection()
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    
    # Leverages the composite B-Tree index (sensor_id, timestamp) for optimized execution
    query = """
        SELECT timestamp, temperature_celsius, humidity_percent 
        FROM atmospheric_readings 
        WHERE sensor_id = %s 
        ORDER BY timestamp DESC 
        LIMIT %s;
    """
    cursor.execute(query, (sensor_id, limit))
    results = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    if not results:
        raise HTTPException(status_code=404, detail=f"No data found for sensor: {sensor_id}")
        
    return results