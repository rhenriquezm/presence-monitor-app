"""Lectura de distancia. Este módulo solo mide; decidir es cosa de detector.py."""

import random
from typing import Protocol


class Sensor(Protocol):
    def read_cm(self) -> float: ...
    def close(self) -> None: ...


class HCSR04:
    def __init__(self, trig_pin: int, echo_pin: int, max_distance_m: float):
        # Import tardío: gpiozero solo hace falta en la Pi.
        from gpiozero import DistanceSensor

        # queue_len=1: sin suavizado de gpiozero, el detector hace su propio filtro.
        self._device = DistanceSensor(
            echo=echo_pin, trigger=trig_pin, max_distance=max_distance_m, queue_len=1
        )

    def read_cm(self) -> float:
        # Sin eco (nada dentro del alcance) gpiozero devuelve max_distance.
        return self._device.distance * 100

    def close(self) -> None:
        self._device.close()


class MockSensor:
    """Simula un pasillo de 150 cm con alguien que pasa cada `period` lecturas."""

    def __init__(self, period: int = 200, duration: int = 10):
        self._period = period
        self._duration = duration
        self._count = 0

    def read_cm(self) -> float:
        self._count += 1
        passing = self._count % self._period >= self._period - self._duration
        return (50.0 if passing else 150.0) + random.uniform(-1, 1)

    def close(self) -> None:
        pass


def create_sensor(kind: str, trig_pin: int, echo_pin: int, max_distance_m: float) -> Sensor:
    if kind == "mock":
        return MockSensor()
    if kind == "hcsr04":
        return HCSR04(trig_pin, echo_pin, max_distance_m)
    raise ValueError(f"Sensor desconocido: {kind!r} (usa 'hcsr04' o 'mock')")
