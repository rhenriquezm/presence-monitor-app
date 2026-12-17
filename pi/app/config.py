from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Config(BaseSettings):
    """Configuración fija, leída de variables de entorno o de .env."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    api_token: str = Field(min_length=16)

    sensor: str = "hcsr04"
    trig_pin: int = 23
    echo_pin: int = 24
    max_distance_m: float = 4.0
    sample_interval_s: float = 0.1

    db_path: str = "presence.db"
    max_events: int = 5000

    ntfy_url: str = "https://ntfy.sh"
    ntfy_topic: str = ""

    static_dir: str = ""
    # Orígenes de la app en desarrollo (Vite) y empaquetada (Capacitor).
    cors_origins: list[str] = [
        "http://localhost:5173",
        "capacitor://localhost",
        "https://localhost",
    ]
