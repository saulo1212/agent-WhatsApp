from pathlib import Path

from dotenv import load_dotenv
from pydantic_ai import Agent

_RAIZ_PROJETO = Path(__file__).resolve().parents[1]
load_dotenv(_RAIZ_PROJETO / ".env")

agent = Agent(
    "groq:openai/gpt-oss-20b",
    instructions=(_RAIZ_PROJETO / "prompts" / "system_prompt.md").read_text(encoding="utf-8"),
    defer_model_check=True,
)
