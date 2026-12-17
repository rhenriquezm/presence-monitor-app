"""Lógica de "evento": un cambio brusco y sostenido respecto a la línea base."""

from collections import deque
from dataclasses import dataclass
from statistics import median


@dataclass(frozen=True)
class Detection:
    distance_cm: float
    baseline_cm: float


class Detector:
    def __init__(
        self,
        threshold_cm: float = 30.0,
        cooldown_s: float = 5.0,
        calibration_samples: int = 20,
        filter_size: int = 3,
        confirm_samples: int = 2,
        rebaseline_s: float = 60.0,
        drift: float = 0.02,
    ):
        self.threshold_cm = threshold_cm
        self.cooldown_s = cooldown_s
        self._calibration_samples = calibration_samples
        self._confirm_samples = confirm_samples
        self._rebaseline_s = rebaseline_s
        self._drift = drift
        self._window: deque[float] = deque(maxlen=filter_size)
        self._calibration: list[float] = []
        self._streak = 0
        self._occupied_since: float | None = None
        self._last_event: float | None = None
        self.baseline_cm: float | None = None
        self.distance_cm: float | None = None

    @property
    def occupied(self) -> bool:
        return self._occupied_since is not None

    def recalibrate(self) -> None:
        self.baseline_cm = None
        self._calibration.clear()
        self._window.clear()
        self._streak = 0
        self._occupied_since = None

    def feed(self, distance_cm: float, now: float) -> Detection | None:
        """Procesa una lectura. `now` es un reloj monótono en segundos."""
        self._window.append(distance_cm)
        value = median(self._window)
        self.distance_cm = value

        if self.baseline_cm is None:
            self._calibration.append(distance_cm)
            if len(self._calibration) >= self._calibration_samples:
                self.baseline_cm = median(self._calibration)
                self._calibration.clear()
            return None

        changed = abs(value - self.baseline_cm) > self.threshold_cm

        # Cuenta lecturas seguidas que contradicen el estado actual.
        self._streak = self._streak + 1 if changed != self.occupied else 0

        if self._streak >= self._confirm_samples:
            self._streak = 0
            if not changed:
                self._occupied_since = None
                return None
            self._occupied_since = now
            if self._last_event is not None and now - self._last_event < self.cooldown_s:
                return None
            self._last_event = now
            return Detection(distance_cm=value, baseline_cm=self.baseline_cm)

        if self._occupied_since is not None:
            # Si el cambio no se va (un mueble, una puerta abierta), es el nuevo fondo.
            if now - self._occupied_since >= self._rebaseline_s:
                self.baseline_cm = value
                self._occupied_since = None
                self._streak = 0
        elif not changed:
            # Sigue las variaciones lentas (temperatura, pequeñas vibraciones).
            self.baseline_cm += (value - self.baseline_cm) * self._drift

        return None
