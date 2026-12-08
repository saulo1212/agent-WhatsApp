from asyncio import Task, TimerHandle, create_task, get_running_loop, sleep, to_thread
from collections import deque
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from logging import getLogger
from time import monotonic

from httpx import HTTPError

from app.agent import agent
from app.config import BUFFER_SEGUNDOS
from app.memory import pegar_historico, salvar_historico
from app.whatsapp import (
    comecar_digitando,
    enviar_mensagem,
    marcar_como_lida,
    parar_digitando,
)


@dataclass
class _FilaContato:
    mensagens: list[str] = field(default_factory=list)
    lotes: deque[str] = field(default_factory=deque)
    temporizador: TimerHandle | None = None
    tarefa: Task[None] | None = None


_filas: dict[str, _FilaContato] = {}
_logger = getLogger(__name__)


def enfileirar_mensagem(contato: str, texto: str) -> None:
    loop = get_running_loop()
    fila = _filas.setdefault(contato, _FilaContato())
    if fila.temporizador is not None:
        fila.temporizador.cancel()
        if fila.temporizador.when() <= loop.time():
            _fechar_lote(contato, fila)

    fila.mensagens.append(texto)
    fila.temporizador = loop.call_later(BUFFER_SEGUNDOS, _fechar_lote, contato, fila)


def _fechar_lote(contato: str, fila: _FilaContato) -> None:
    fila.temporizador = None
    fila.lotes.append("\n".join(fila.mensagens))
    fila.mensagens.clear()
    if fila.tarefa is None:
        fila.tarefa = create_task(_responder_lotes(contato, fila))


async def _responder_lotes(contato: str, fila: _FilaContato) -> None:
    try:
        while fila.lotes:
            texto = fila.lotes.popleft()
            try:
                await _responder(contato, texto)
            except Exception:
                _logger.exception("Falha ao responder a um lote de mensagens do WhatsApp")
    finally:
        fila.tarefa = None
        if fila.temporizador is None:
            del _filas[contato]


async def _responder(contato: str, texto: str) -> None:
    historico = await to_thread(pegar_historico, contato)
    await _atualizar_presenca(marcar_como_lida, contato)
    try:
        await _atualizar_presenca(comecar_digitando, contato)
        inicio = monotonic()
        resposta = await agent.run(texto, message_history=historico)
        tempo_alvo = min(8.0, 1.0 + 0.04 * len(resposta.output))
        atraso = tempo_alvo - (monotonic() - inicio)
        if atraso > 0:
            await sleep(atraso)

        await to_thread(salvar_historico, contato, resposta.all_messages())
    finally:
        await _atualizar_presenca(parar_digitando, contato)

    try:
        await enviar_mensagem(contato, resposta.output)
    except HTTPError:
        await to_thread(salvar_historico, contato, historico)
        raise


async def _atualizar_presenca(acao: Callable[[str], Awaitable[None]], contato: str) -> None:
    try:
        await acao(contato)
    except HTTPError as erro:
        _logger.warning("Falha no WAHA em %s (%s)", acao.__name__, type(erro).__name__)
