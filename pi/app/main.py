import asyncio
import logging
from contextlib import asynccontextmanager, suppress
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .api import routes, ws
from .config import Config
from .db.repository import Repository
from .monitor import Monitor
from .notify.ntfy import Notifier
from .sensor.hcsr04 import create_sensor


def create_app(config: Config | None = None) -> FastAPI:
    config = config or Config()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        sensor = create_sensor(
            config.sensor, config.trig_pin, config.echo_pin, config.max_distance_m
        )
        repository = Repository(config.db_path, config.max_events)
        monitor = Monitor(
            sensor,
            repository,
            Notifier(config.ntfy_url, config.ntfy_topic),
            config.sample_interval_s,
        )
        app.state.monitor = monitor
        task = asyncio.create_task(monitor.run())
        try:
            yield
        finally:
            task.cancel()
            with suppress(asyncio.CancelledError):
                await task
            sensor.close()
            repository.close()

    app = FastAPI(title="Presence monitor", lifespan=lifespan)
    app.state.config = config
    app.add_middleware(
        CORSMiddleware,
        allow_origins=config.cors_origins,
        allow_methods=["GET", "PUT", "POST"],
        allow_headers=["Authorization", "Content-Type"],
    )
    app.include_router(routes.router)
    app.include_router(ws.router)

    # Al final, para que no tape las rutas de la API.
    if config.static_dir and Path(config.static_dir).is_dir():
        app.mount("/", StaticFiles(directory=config.static_dir, html=True), name="app")

    return app
