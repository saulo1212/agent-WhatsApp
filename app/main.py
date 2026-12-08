from typing import Any

from fastapi import FastAPI

from app.ritmo import enfileirar_mensagem

app = FastAPI()


@app.post("/webhook", status_code=204)
async def webhook(evento: dict[str, Any]) -> None:
    payload = evento.get("payload")
    if evento.get("event") != "message" or not isinstance(payload, dict):
        return

    contato = payload.get("from")
    texto = payload.get("body")
    if (
        payload.get("fromMe")
        or not isinstance(contato, str)
        or not contato
        or contato.endswith("@g.us")
        or contato == "status@broadcast"
        or not isinstance(texto, str)
        or not texto.strip()
    ):
        return

    enfileirar_mensagem(contato, texto)
