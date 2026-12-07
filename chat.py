import os

from app.agent import agent
from app.memory import pegar_historico, salvar_historico


def main() -> None:
    os.environ["PYDANTIC_AI_NO_BANNER"] = "1"
    contato = "pedro"

    while True:
        message = input("Você: ")
        if message.strip().casefold() == "sair":
            return

        parts = message.strip().split(maxsplit=1)
        if parts and parts[0] == "/contato":
            if len(parts) == 1:
                print("Use /contato nome para trocar de contato.")
                continue

            contato = parts[1]
            print(f"Contato atual: {contato}")
            continue

        historico = pegar_historico(contato)
        response = agent.run_sync(message, message_history=historico)
        salvar_historico(contato, response.all_messages())
        print(f"Agente: {response.output}")


if __name__ == "__main__":
    main()
