import logging

import httpx

log = logging.getLogger(__name__)


class Notifier:
    def __init__(self, url: str, topic: str):
        self._url = url.rstrip("/")
        self._topic = topic

    async def send(self, message: str) -> None:
        """Nunca lanza: perder un aviso no debe detener el sensor."""
        if not self._topic:
            return
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.post(
                    f"{self._url}/{self._topic}",
                    content=message.encode(),
                    headers={"Title": "Presencia detectada", "Tags": "walking"},
                )
                response.raise_for_status()
        except httpx.HTTPError as error:
            # Sin el detalle: incluiría la URL con el topic.
            log.warning("No se pudo enviar el aviso a ntfy (%s)", type(error).__name__)
