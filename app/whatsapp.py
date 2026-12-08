import httpx

from app.config import WAHA_API_KEY, WAHA_URL

_SESSAO_PRESENCA = "default"


async def enviar_mensagem(chat_id: str, texto: str) -> None:
    await _post_waha("sendText", chat_id, "barbearia", text=texto)


async def marcar_como_lida(chat_id: str) -> None:
    await _post_waha("sendSeen", chat_id, _SESSAO_PRESENCA)


async def comecar_digitando(chat_id: str) -> None:
    await _post_waha("startTyping", chat_id, _SESSAO_PRESENCA)


async def parar_digitando(chat_id: str) -> None:
    await _post_waha("stopTyping", chat_id, _SESSAO_PRESENCA)


async def _post_waha(rota: str, chat_id: str, sessao: str, **dados: str) -> None:
    async with httpx.AsyncClient(timeout=15.0) as cliente:
        resposta = await cliente.post(
            f"{WAHA_URL}/api/{rota}",
            headers={"X-Api-Key": WAHA_API_KEY},
            json={"session": sessao, "chatId": chat_id, **dados},
        )
        resposta.raise_for_status()
