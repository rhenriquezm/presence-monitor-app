"""Une sensor, detector, base de datos, avisos y clientes en vivo."""

import asyncio
import logging
import time

from .api.ws import Hub
from .db.models import Settings
from .db.repository import Repository
from .notify.ntfy import Notifier
from .sensor.detector import Detection, Detector
from .sensor.hcsr04 import Sensor

log = logging.getLogger(__name__)


class Monitor:
    def __init__(self, sensor: Sensor, repository: Repository, notifier: Notifier, interval_s: float):
        self.sensor = sensor
        self.repository = repository
        self.notifier = notifier
        self.interval_s = interval_s
        self.detector = Detector()
        self.hub = Hub()
        self.sensor_ok = False
        self._tasks: set[asyncio.Task] = set()
        self.apply_settings(repository.get_settings(), save=False)

    def apply_settings(self, settings: Settings, save: bool = True) -> None:
        if save:
            self.repository.save_settings(settings)
        self.settings = settings
        self.detector.threshold_cm = settings.threshold_cm
        self.detector.cooldown_s = settings.cooldown_s

    def status(self) -> dict:
        d = self.detector
        return {
            "sensor_ok": self.sensor_ok,
            "calibrating": d.baseline_cm is None,
            "occupied": d.occupied,
            "distance_cm": None if d.distance_cm is None else round(d.distance_cm, 1),
            "baseline_cm": None if d.baseline_cm is None else round(d.baseline_cm, 1),
        }

    async def run(self) -> None:
        last_push = 0.0
        while True:
            try:
                distance = await asyncio.to_thread(self.sensor.read_cm)
                detection = self.detector.feed(distance, time.monotonic())
                self.sensor_ok = True
                if detection:
                    await self._record(detection)
                if time.monotonic() - last_push >= 1:
                    last_push = time.monotonic()
                    await self.hub.broadcast({"type": "status", "status": self.status()})
            except Exception:
                log.exception("Error en el ciclo del sensor")
                self.sensor_ok = False
                await asyncio.sleep(2)
            await asyncio.sleep(self.interval_s)

    async def _record(self, detection: Detection) -> None:
        event = self.repository.add_event(detection.distance_cm, detection.baseline_cm)
        await self.hub.broadcast({"type": "event", "event": event.model_dump()})
        if self.settings.notifications_enabled:
            # En segundo plano: una red lenta no debe frenar las lecturas.
            task = asyncio.create_task(
                self.notifier.send(f"Distancia {event.distance_cm:.0f} cm")
            )
            self._tasks.add(task)
            task.add_done_callback(self._tasks.discard)
