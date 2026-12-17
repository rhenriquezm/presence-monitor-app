from pydantic import BaseModel, Field


class Event(BaseModel):
    id: int
    timestamp: str  # ISO 8601 en UTC
    distance_cm: float
    baseline_cm: float


class Settings(BaseModel):
    """Ajustes que se cambian desde la app y se guardan en la base."""

    threshold_cm: float = Field(30.0, ge=5, le=300)
    cooldown_s: float = Field(5.0, ge=0, le=3600)
    notifications_enabled: bool = True
