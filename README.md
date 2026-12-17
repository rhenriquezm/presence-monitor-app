# presence-monitor-app

Monitor de presencia.

Sensor HC-SR04 en una Raspberry Pi 3 que detecta el paso por un pasillo o puerta,
guarda el historial, avisa al celular (ntfy) y se consulta desde una PWA.
Ver [PLAN.md](PLAN.md), [cableado](docs/wiring.md) y [arquitectura](docs/architecture.md).

## Desarrollo sin hardware

Backend (Python 3.11 o superior):

```sh
cd pi
python3 -m venv .venv
.venv/bin/pip install -e '.[dev]'
.venv/bin/pytest
SENSOR=mock API_TOKEN=solo-para-desarrollo-123 NTFY_TOPIC= \
  .venv/bin/uvicorn --factory app.main:create_app --reload
```

App (Node 24):

```sh
cd app
npm install
npm run dev
```

En Ajustes: URL `http://localhost:8000` y el mismo token.

## Instalación en la Pi

Raspberry Pi OS con SSH, WiFi y [Tailscale](https://tailscale.com/download/linux).
Copia la carpeta `pi/` (sin `.venv`) a la Pi, por ejemplo a `~/pi`, y ejecuta allí:

```sh
sudo apt install -y python3-venv python3-gpiozero python3-lgpio rsync
sudo useradd --system --no-create-home presence
sudo useradd --create-home --shell /bin/bash deploy
sudo install -d -o deploy -g deploy /opt/presence /opt/presence/pi /opt/presence/app
sudo -u deploy cp -r ~/pi/. /opt/presence/pi/      # ~/pi debe ser legible por deploy
sudo -u deploy python3 -m venv --system-site-packages /opt/presence/venv
sudo -u deploy /opt/presence/venv/bin/pip install -e '/opt/presence/pi[pi]'

# Secretos
sudo cp /opt/presence/pi/.env.example /opt/presence/pi/.env
sudo nano /opt/presence/pi/.env                    # API_TOKEN y NTFY_TOPIC
sudo chown root:presence /opt/presence/pi/.env
sudo chmod 640 /opt/presence/pi/.env

# Servicio
sudo cp /opt/presence/pi/deploy/presence.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now presence
sudo tailscale serve --bg 8000                     # HTTPS dentro de tu tailnet
```

Para publicar la app a mano: `npm run build` en tu computador y copia `app/dist`
a `/opt/presence/app/dist`; luego `sudo systemctl restart presence`.

En el iPhone: abre la URL HTTPS de la Pi en Safari, "Añadir a pantalla de inicio",
e instala la app ntfy suscrita a tu topic.

## Deploy con GitHub Actions

En la Pi, agrega la clave pública de deploy a `/home/deploy/.ssh/authorized_keys` y
permite solo el reinicio del servicio:

```sh
echo 'deploy ALL=(root) NOPASSWD: /usr/bin/systemctl restart presence' |
  sudo tee /etc/sudoers.d/presence
sudo chmod 440 /etc/sudoers.d/presence
```

En el repo de GitHub:

| Secret | Valor |
|---|---|
| `TS_AUTHKEY` | Clave de Tailscale efímera y reutilizable (vence: hay que renovarla) |
| `PI_HOST` | Nombre de la Pi en Tailscale |
| `PI_SSH_KEY` | Clave privada del usuario `deploy` |
| `PI_KNOWN_HOSTS` | Salida de `ssh-keyscan <PI_HOST>` |
| `PI_URL` | `https://<pi>.<tailnet>.ts.net` |
| `API_TOKEN` | El mismo del `.env` |

Por último crea la variable (no secret) `DEPLOY_ENABLED=true`.

El servicio ejecuta lo que `deploy` copia: quien tenga esa clave controla el
código del monitor. El archivo `.service` no se actualiza solo con el deploy.

## Capacitor (opcional)

```sh
cd app
npm install @capacitor/ios      # o @capacitor/android
npm run build
npx cap add ios && npx cap sync
```
