# Arquitectura

```
[HC-SR04] → hcsr04.py → detector.py → monitor.py ─┬→ SQLite
                                                  ├→ WebSocket → app
                                                  └→ ntfy → push al celular
                                      API REST  ←──── app
```

## Detector

1. Calibra la línea base con la mediana de las primeras 20 lecturas.
2. Filtra cada lectura con la mediana de las últimas 3.
3. Hay evento si el cambio supera el umbral durante 2 lecturas seguidas.
4. No repite el evento mientras el cambio siga, ni antes de que pase la pausa.
5. Si el cambio dura más de 60 s, pasa a ser la nueva línea base.

## API

Todo requiere `Authorization: Bearer <API_TOKEN>`.

| Ruta | Qué hace |
|---|---|
| `GET /status` | Estado del sensor y distancia actual |
| `GET /events?limit=&before_id=` | Historial, del más nuevo al más antiguo |
| `GET` / `PUT /settings` | Umbral, pausa y notificaciones |
| `POST /calibrate` | Vuelve a medir la línea base |
| `WS /ws` | Primer mensaje `{"type":"auth","token":"…"}`; luego llegan `status` y `event` |
