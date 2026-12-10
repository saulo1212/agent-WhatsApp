# Duda · Agente de WhatsApp

A Duda é a assistente virtual da Barbearia Navalha. Ela responde em português a perguntas sobre preços, horários e endereço. Quando alguém pede um agendamento, a Duda pergunta o dia e o horário de preferência e informa que a confirmação fica com a equipe. O projeto ainda não tem integração com agenda.

## Como funciona

```mermaid
flowchart LR
    A[Cliente no WhatsApp] <-->|Mensagens| B[WAHA]
    B -->|POST /webhook| C[FastAPI]
    C --> D[Fila por contato]
    D --> E[Pydantic AI]
    E <-->|Geração da resposta| F[Groq]
    E -->|Resposta| B
    D <-->|Histórico da conversa| G[Arquivos JSON]
```

- O webhook recebe mensagens de texto em conversas individuais e ignora grupos, status e mensagens enviadas pela própria conta.
- A fila reúne mensagens consecutivas do mesmo contato após dois segundos de pausa, por padrão. Assim, uma pergunta dividida em várias mensagens recebe uma resposta só.
- O histórico recente de cada contato fica em `historico/`, fora do controle de versão.

## Comece pelo terminal

Use Python 3.12 e uma chave da Groq. O modo terminal funciona sem Docker e sem uma conta de WhatsApp conectada.

```powershell
git clone https://github.com/saulo1212/agent-WhatsApp.git
cd agent-WhatsApp
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Preencha `GROQ_API_KEY` no `.env` e abra o chat com o comando abaixo.

```powershell
.\.venv\Scripts\python.exe chat.py
```

Experimente perguntar “Quanto custa corte e barba?”. Use `/contato nome` para trocar o histórico ativo e `sair` para fechar o chat.

## Conecte o WhatsApp

Com o Docker Desktop em execução, preencha também `WAHA_API_KEY`, `WAHA_DASHBOARD_USERNAME` e `WAHA_DASHBOARD_PASSWORD` no `.env`. A configuração usa `http://localhost:3000` para acessar o WAHA e `http://host.docker.internal:8000/webhook` para entregar os eventos ao FastAPI.

1. Inicie o WAHA.

   ```powershell
   docker compose up -d waha
   ```

2. Inicie a aplicação Python na máquina host.

   ```powershell
   .\.venv\Scripts\python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8000
   ```

3. Abra o [painel local do WAHA](http://localhost:3000/dashboard), configure a chave de API no painel e conecte sua conta por QR Code na sessão `barbearia`. Use uma versão do WAHA que aceite sessões com nome personalizado. [Documentação de sessões do WAHA](https://waha.devlike.pro/docs/how-to/sessions/)
4. Envie uma mensagem de texto de outro número para a conta conectada e acompanhe a resposta pelo WhatsApp. A [documentação interativa do FastAPI](http://localhost:8000/docs) mostra o endpoint do webhook.

O nome `barbearia` está definido no envio de respostas em [`app/whatsapp.py`](app/whatsapp.py). O código usa a sessão `default` para confirmações de leitura e indicadores de digitação. Se essa sessão estiver indisponível, a aplicação registra a falha de presença e continua tentando responder pela sessão `barbearia`.

## Configuração

| Variável | Uso |
| --- | --- |
| `GROQ_API_KEY` | Chave usada pelo agente para acessar o modelo `openai/gpt-oss-20b` na Groq. |
| `WAHA_URL` | Endereço da API do WAHA. O padrão é `http://localhost:3000`. |
| `WAHA_API_KEY` | Chave da API usada para autenticar as chamadas ao WAHA. |
| `WAHA_DASHBOARD_USERNAME` e `WAHA_DASHBOARD_PASSWORD` | Credenciais de acesso ao painel do WAHA. |
| `BUFFER_SEGUNDOS` | Tempo de pausa para reunir mensagens do contato. O padrão é `2`. |

## Personalize o atendimento

Edite [`prompts/system_prompt.md`](prompts/system_prompt.md) para ajustar tom, preços, horários e regras de atendimento. O modelo fica em [`app/agent.py`](app/agent.py), e a fila por contato em [`app/ritmo.py`](app/ritmo.py). Reinicie a aplicação depois de alterar o prompt ou as variáveis de ambiente.
