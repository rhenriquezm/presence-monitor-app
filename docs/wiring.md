# Conexión del HC-SR04

| HC-SR04 | Raspberry Pi 3 |
|---|---|
| Vcc | 5V (pin 2) |
| Gnd | GND (pin 6) |
| Trig | GPIO23 (pin 16) |
| Echo | GPIO24 (pin 18), **a través de un divisor de voltaje** |

```
Echo ──[1 kΩ]──┬── GPIO24
               └──[2 kΩ]── GND
```

Echo entrega 5 V y los GPIO toleran 3,3 V; el divisor deja 5 × 2/3 ≈ 3,3 V.
Conecta y revisa todo con la Pi apagada.

Prueba (en la Pi): `python3 pi/scripts/read_distance.py`. Acerca y aleja la mano:
la distancia debe seguirla de forma estable.
