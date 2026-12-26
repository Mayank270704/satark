from pydantic_settings import BaseSettings, SettingsConfigDict

from .paths import ROOT


class Settings(BaseSettings):
    """Read from environment variables or a .env file. Every name starts with SATARK_."""

    model_config = SettingsConfigDict(env_prefix="SATARK_", env_file=ROOT / ".env",
                                      extra="ignore")

    database_url: str = f"sqlite:///{ROOT / 'satark.db'}"
    llm: str = "off"  # "ollama:llama3.2:3b", "google_genai:<model>", or "off"
    embeddings: str = "off"  # "ollama:paraphrase-multilingual" or "off"
    ollama_url: str = "http://localhost:11434"
    llm_timeout: float = 120
    allowed_origins: str = "http://localhost:3000"
    admin_token: str = ""  # the developer page is disabled while this is empty
    checks_per_minute: int = 10
    keep_days: int = 30


settings = Settings()
