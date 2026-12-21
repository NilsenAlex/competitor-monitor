from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT_DIR = Path(__file__).resolve().parents[1]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ROOT_DIR / ".env", env_file_encoding="utf-8", extra="ignore")

    ai_provider: str = "openai"
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    proxy_api_key: str = ""
    ai_base_url: str = ""
    ai_model: str = ""
    api_host: str = "127.0.0.1"
    api_port: int = 8000
    history_file: str = "data/history.json"
    max_history_items: int = 10
    parser_timeout: int = 20
    max_image_mb: int = 10

    @property
    def active_api_key(self) -> str:
        provider = self.ai_provider.strip().lower()
        return self.proxy_api_key.strip() if provider == "proxyapi" else self.openai_api_key.strip()

    @property
    def active_model(self) -> str:
        return self.ai_model.strip() or self.openai_model.strip() or "gpt-4o-mini"

    @property
    def resolved_history_file(self) -> Path:
        path = Path(self.history_file)
        return path if path.is_absolute() else ROOT_DIR / path


settings = Settings()
