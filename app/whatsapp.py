import httpx

from app.config import WAHA_API_KEY, WAHA_URL


async def enviar_mensagem(chat_id: str, texto: str) -> None:
    async with httpx.AsyncClient(timeout=15.0) as cliente:
        resposta = await cliente.post(
            f"{WAHA_URL}/api/sendText",
            headers={"X-Api-Key": WAHA_API_KEY},
            json={"session": "barbearia", "chatId": chat_id, "text": texto},
        )
        resposta.raise_for_status()
