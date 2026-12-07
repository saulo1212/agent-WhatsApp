from asyncio import Lock, to_thread
from typing import Any
from weakref import WeakValueDictionary

from fastapi import FastAPI, HTTPException
from httpx import HTTPError

from app.agent import agent
from app.memory import pegar_historico, salvar_historico
from app.whatsapp import enviar_mensagem

app = FastAPI()
_locks_por_contato = WeakValueDictionary[str, Lock]()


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

    async with _locks_por_contato.setdefault(contato, Lock()):
        historico = await to_thread(pegar_historico, contato)
        resposta = await agent.run(texto, message_history=historico)
        await to_thread(salvar_historico, contato, resposta.all_messages())
        try:
            await enviar_mensagem(contato, resposta.output)
        except HTTPError:
            await to_thread(salvar_historico, contato, historico)
            raise HTTPException(502, "Falha ao enviar a resposta pelo WAHA.") from None
