import re
from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile

from pydantic_ai.messages import (
    ModelMessage,
    ModelMessagesTypeAdapter,
    ModelRequest,
    UserPromptPart,
)

_LIMITE_MENSAGENS = 20
_PASTA_HISTORICO = Path(__file__).resolve().parents[1] / "historico"
_CARACTERES_SEGUROS = b"abcdefghijklmnopqrstuvwxyz0123456789 ._@+-"
_NOME_RESERVADO = re.compile(r"aux|con|nul|prn|com[0-9]|lpt[0-9]")


def pegar_historico(contato: str) -> list[ModelMessage]:
    try:
        dados = _arquivo_do_contato(contato).read_bytes()
    except FileNotFoundError:
        return []

    mensagens = ModelMessagesTypeAdapter.validate_json(dados)
    return _limitar_historico(mensagens)


def salvar_historico(contato: str, mensagens: list[ModelMessage]) -> None:
    arquivo = _arquivo_do_contato(contato)
    dados = ModelMessagesTypeAdapter.dump_json(_limitar_historico(mensagens), indent=2)
    arquivo.parent.mkdir(parents=True, exist_ok=True)

    temporario = NamedTemporaryFile(dir=arquivo.parent, delete=False)
    caminho_temporario = Path(temporario.name)
    try:
        with temporario:
            temporario.write(dados)
        caminho_temporario.replace(arquivo)
    finally:
        caminho_temporario.unlink(missing_ok=True)


def _arquivo_do_contato(contato: str) -> Path:
    # Escapa maiúsculas também, pois o Windows pode confundir Pedro com pedro.
    identificador = contato.encode("utf-8")
    nome = "".join(
        chr(byte) if byte in _CARACTERES_SEGUROS else f"%{byte:02x}"
        for byte in identificador
    )
    if nome.startswith(" "):
        nome = f"%20{nome[1:]}"
    if _NOME_RESERVADO.fullmatch(nome.partition(".")[0].rstrip()):
        nome = f"~{nome}"
    if len(nome) > 200:
        nome = f"~{sha256(identificador).hexdigest()}"
    return _PASTA_HISTORICO / f"{nome}.json"


def _limitar_historico(mensagens: list[ModelMessage]) -> list[ModelMessage]:
    recentes = mensagens[-_LIMITE_MENSAGENS:]
    for indice, mensagem in enumerate(recentes):
        if isinstance(mensagem, ModelRequest) and any(
            isinstance(parte, UserPromptPart) for parte in mensagem.parts
        ):
            return recentes[indice:]

    return []
