"""Choosing the language model and the embedding model from the settings."""

from functools import lru_cache

from langchain.chat_models import init_chat_model
from langchain_core.language_models import BaseChatModel

from .config import settings


@lru_cache
def chat_model() -> BaseChatModel | None:
    if settings.llm == "off":
        return None
    options: dict = {"temperature": 0}
    if settings.llm.startswith("ollama:"):
        options |= {"num_ctx": 4096, "seed": 7, "base_url": settings.ollama_url,
                    "client_kwargs": {"timeout": settings.llm_timeout}}
    else:
        options |= {"timeout": settings.llm_timeout, "max_retries": 1}
    return init_chat_model(settings.llm, **options)


@lru_cache
def _embedder():
    if settings.embeddings == "off":
        return None
    provider, _, name = settings.embeddings.partition(":")
    if provider != "ollama":
        raise ValueError("SATARK_EMBEDDINGS must be 'off' or 'ollama:<model>'")
    from langchain_ollama import OllamaEmbeddings

    return OllamaEmbeddings(model=name, base_url=settings.ollama_url)


def embed(texts: list[str]) -> list[list[float]] | None:
    model = _embedder()
    return None if model is None else model.embed_documents(texts)
