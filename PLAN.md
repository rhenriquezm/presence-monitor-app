# Detector de presencia: Raspberry Pi 3 + app móvil

Proyecto personal: un sensor ultrasónico HC-SR04 conectado a una Raspberry Pi 3 detecta cambios de distancia (paso por un pasillo o puerta). La Pi registra los eventos, avisa al celular con una notificación push y una app híbrida (PWA con Capacitor) muestra el estado y el historial.

## Stack

| Pieza | Tecnología |
|---|---|
| Sensor | HC-SR04 (ultrasónico) |
| Lectura del sensor | Python + gpiozero |
| Backend | FastAPI (REST + WebSocket) |
| Base de datos | SQLite |
| Notificaciones | ntfy (push) |
| Acceso remoto | Tailscale (VPN + HTTPS con `tailscale serve`) |
| App | Vite + React o Vue, empaquetada con Capacitor, usable como PWA |
| CI/CD | GitHub Actions |

## Arquitectura

```
[HC-SR04] --GPIO--> [Raspberry Pi 3]
                      ├─ Lector del sensor (Python + gpiozero)
                      ├─ API FastAPI (REST + WebSocket)
                      └─ SQLite (historial de eventos)
                           │                    │
                           │ HTTP               │ Tailscale (HTTPS)
                           ▼                    ▼
                         ntfy ──push──>      App móvil (PWA / Capacitor)
```

Flujo de un evento:

1. El sensor detecta un cambio de distancia y el servicio Python lo registra.
2. La API guarda el evento en SQLite.
3. La Pi envía un aviso a ntfy y llega la notificación push al celular.
4. Al abrir la app, consulta el historial por REST y recibe eventos nuevos por WebSocket, todo por Tailscale.

## Conexión del sensor

| HC-SR04 | Raspberry Pi 3 |
|---|---|
| Vcc | 5V (pin 2) |
| Gnd | GND (pin 6) |
| Trig | GPIO23 (pin 16) |
| Echo | GPIO24 (pin 18), pasando por un divisor de voltaje |

El pin Echo entrega 5 V y los GPIO de la Pi toleran 3,3 V. Divisor: Echo -> 1 kΩ -> punto medio (a GPIO24) -> 2 kΩ -> GND. Con la Pi apagada, revisa que Vcc vaya a 5V y las resistencias estén bien puestas.

## Estructura del repositorio

```
presence-monitor-app/
├── README.md
├── PLAN.md
├── docs/
│   ├── wiring.md
│   └── architecture.md
├── pi/
│   ├── pyproject.toml
│   ├── .env.example
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── sensor/
│   │   │   ├── hcsr04.py        # lectura de distancia
│   │   │   └── detector.py      # lógica de "evento"
│   │   ├── api/
│   │   │   ├── routes.py        # /status, /events, /settings
│   │   │   ├── ws.py            # eventos en vivo
│   │   │   └── auth.py          # token simple
│   │   ├── db/
│   │   │   ├── models.py
│   │   │   └── repository.py
│   │   └── notify/
│   │       └── ntfy.py
│   ├── tests/
│   └── deploy/
│       └── presence.service     # systemd
└── app/
    ├── package.json
    ├── capacitor.config.ts
    ├── vite.config.ts
    ├── src/
    │   ├── main.ts
    │   ├── api/                 # cliente REST y WebSocket
    │   ├── stores/
    │   ├── pages/               # Home, Events, Settings
    │   └── components/
    ├── public/
    │   └── manifest.webmanifest
    └── ios/ android/            # los genera Capacitor si se necesitan
```

Decisiones de diseño:

- El sensor está separado de la detección (`hcsr04.py` mide, `detector.py` decide), para poder cambiar de sensor sin tocar el resto.
- La URL de la Pi y el token se configuran en Settings, no van fijos en el código.
- Los secretos van en `.env`, nunca en el repo.
- `presence.service` hace que el backend arranque solo con la Pi.

## Paso a paso

### Fase 1: Hardware

1. Instalar Raspberry Pi OS en la SD, activar SSH y conectar a WiFi.
2. Conectar el HC-SR04 según la tabla de arriba.
3. Escribir un script corto en Python (gpiozero) que imprima la distancia y comprobar que las mediciones tengan sentido.

### Fase 2: Backend en la Pi

4. Crear `pi/` con FastAPI: `/status`, `/events` y un WebSocket.
5. Agregar el detector: hay evento cuando la distancia cambia de golpe respecto a una línea base.
6. Guardar los eventos en SQLite.
7. Agregar un token simple para autenticar la API; guardar secretos en `.env`.
8. Dejar el backend como servicio de systemd.

### Fase 3: Red y notificaciones

9. Instalar Tailscale en la Pi y en el iPhone; activar HTTPS con `tailscale serve`.
10. Crear un topic en ntfy, instalar la app ntfy en el iPhone y hacer que el backend envíe un aviso en cada evento.

### Fase 4: App

11. Crear `app/` con Vite y Capacitor, con las páginas Home, Events y Settings.
12. Conectar la app por REST y WebSocket a la URL de la Pi.
13. Agregar el manifest para usarla como PWA y probarla en Safari con "Añadir a pantalla de inicio".

### Fase 5: Deploy y CI/CD

14. Subir el repo a GitHub (con `.env` en `.gitignore`).
15. Crear el workflow de GitHub Actions: tests, build de la app, conexión por Tailscale (`tailscale/github-action` con clave efímera en Secrets), `rsync` a la Pi y reinicio del servicio.
16. Terminar el workflow con un chequeo a `/status`.

### Fase 6: Publicación (opcional)

17. Escribir un README con el esquema, el diagrama y fotos del montaje.
18. Publicar el proyecto en GitHub y, si se quiere, un artículo en el sitio personal.

Orden mínimo para ver algo funcionando: pasos 1 a 3, luego 4 a 6, y después 11 a 13.

## Deploy

- Backend: corre en la Pi como servicio de systemd.
- App (PWA): se sirve desde la Pi (FastAPI con archivos estáticos, o Caddy/nginx). Alternativa: Cloudflare Pages o Netlify.
- HTTPS: si el frontend está en un hosting HTTPS y la Pi responde por HTTP, el navegador bloquea las llamadas. Se resuelve con Tailscale HTTPS (`tailscale serve`).

## CI/CD con GitHub Actions

Opción recomendada: workflow en GitHub, conexión a la Pi por Tailscale, `rsync`/`ssh` y reinicio del servicio.

```
push a main -> tests + build de la app
            -> conexión por Tailscale
            -> copia pi/ y app/dist a la Pi
            -> systemctl restart presence
            -> chequeo de /status
```

Buenas prácticas:

- Usuario dedicado en la Pi con permisos mínimos para el deploy.
- Claves en GitHub Secrets.
- Deploy solo desde `main` y después de pasar los tests.
- Un runner self-hosted en la Pi solo conviene en un repo privado y consume recursos (1 GB de RAM).

App nativa (opcional):

- Android: runner de Ubuntu con Gradle genera APK/AAB.
- iOS: runner macOS más `fastlane` para TestFlight; requiere cuenta de desarrollador de pago.

## Pruebas en iPhone

- Sin Mac: PWA en Safari ("Añadir a pantalla de inicio") más la app ntfy para los push.
- Con Mac: Xcode para instalar la app nativa; con Apple ID gratuito la instalación caduca a los 7 días.
- Los push propios (APNs/FCM) requieren cuenta de pago; por eso se parte con ntfy.
- Safari no mantiene el WebSocket abierto con la app cerrada; por eso las alertas van por push.

## Limitaciones a tener en cuenta

- El HC-SR04 tiene un cono estrecho (unos 15°): sirve para detectar paso por un punto fijo, no cubre una habitación entera como un PIR.
- Superficies blandas o muy inclinadas pueden dar mediciones malas.
- Guardar snapshots o historial con rotación para no llenar la SD.

## Ideas para después

- Cámara que se active solo cuando el sensor detecta algo.
- Medir nivel de agua de un estanque con el mismo sensor.
- Cambiar o sumar un sensor PIR.
- Contador de entradas y salidas.
