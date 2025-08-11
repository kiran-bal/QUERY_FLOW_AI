from functools import lru_cache
from pydantic_settings import BaseSettings
from pydantic import Field
from typing import List
import json
from pathlib import Path


class Settings(BaseSettings):
    # CORS
    cors_allow_origins: List[str] = Field(
        default_factory=lambda: [
            "http://localhost:3000",
            "http://127.0.0.1:3000",
            "http://localhost",
        ]
    )

    # LLM providers
    openai_api_key: str | None = None
    anthropic_api_key: str | None = None
    mistral_api_key: str | None = None

    # Local providers
    ollama_base_url: str = "http://localhost:11434"
    lmstudio_base_url: str = "http://localhost:1234/v1"

    # Config file for available models and defaults
    config_dir: str = str(Path(__file__).resolve().parents[2] / "config")
    config_file: str = "config.json"
    default_model: str = "ollama:qwen2.5:1.5b"
    cloud_models: List[dict] = Field(default_factory=list)
    local_models: List[dict] = Field(default_factory=list)
    
    @property
    def models(self) -> List[dict]:
        """Get all available models (local + cloud)"""
        return self.local_models + self.cloud_models

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    s = Settings()
    try:
        cfg_path = Path(s.config_dir) / s.config_file
        if cfg_path.exists():
            data = json.loads(cfg_path.read_text())
            s.default_model = data.get("default_model", s.default_model)
            s.cloud_models = data.get("cloud_models", [])
            s.local_models = data.get("local_models", [])
    except Exception:
        pass
    return s


