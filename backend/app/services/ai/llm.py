from typing import Optional, Type, TypeVar
from pydantic import BaseModel
from langchain_openai import ChatOpenAI

from app.core.config import get_settings

T = TypeVar("T", bound=BaseModel)


def is_llm_configured() -> bool:
    settings = get_settings()
    return bool(settings.OPENAI_API_KEY and settings.OPENAI_API_KEY.strip())


def get_chat_model(model_override: Optional[str] = None, temperature_override: Optional[float] = None) -> Optional[ChatOpenAI]:
    settings = get_settings()
    if not is_llm_configured():
        return None
    return ChatOpenAI(
        api_key=settings.OPENAI_API_KEY,
        model=model_override or settings.OPENAI_MODEL,
        temperature=temperature_override if temperature_override is not None else settings.LLM_TEMPERATURE,
        timeout=30,
        max_retries=2,
    )


def invoke_structured(
    schema: Type[T],
    system_prompt: str,
    user_prompt: str,
    model_override: Optional[str] = None,
) -> Optional[T]:
    llm = get_chat_model(model_override=model_override)
    if not llm:
        return None
    structured = llm.with_structured_output(schema)
    return structured.invoke([
        ("system", system_prompt),
        ("human", user_prompt),
    ])
