#!/usr/bin/env python3
"""Fase 1, paso 3: imprime la distancia para validar el cableado.

Solo necesita gpiozero, que viene con Raspberry Pi OS:  python3 read_distance.py
"""

from time import sleep

from gpiozero import DistanceSensor

sensor = DistanceSensor(echo=24, trigger=23, max_distance=4)

try:
    while True:
        print(f"{sensor.distance * 100:6.1f} cm")
        sleep(0.5)
except KeyboardInterrupt:
    pass
finally:
    sensor.close()
