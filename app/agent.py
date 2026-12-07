from pydantic_ai import Agent

from app.config import RAIZ_PROJETO

agent = Agent(
    "groq:openai/gpt-oss-20b",
    instructions=(RAIZ_PROJETO / "prompts" / "system_prompt.md").read_text(encoding="utf-8"),
    defer_model_check=True,
)
