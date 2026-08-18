from pydantic import BaseModel, Field, field_validator
from datetime import datetime

class SensorReading(BaseModel):
    # Field(...) means this is required. Max length protects database memory.
    sensor_id: str = Field(..., max_length=50)
    timestamp: datetime
    temperature_celsius: float
    humidity_percent: float

    # Custom validation logic to catch sensor malfunctions
    @field_validator('temperature_celsius')
    def validate_temperature(cls, value):
        if not (-90.0 <= value <= 60.0):
            raise ValueError(f"Impossible temperature recorded: {value}°C")
        return value

    @field_validator('humidity_percent')
    def validate_humidity(cls, value):
        if not (0.0 <= value <= 100.0):
            raise ValueError(f"Humidity must be between 0 and 100, got: {value}")
        return value