from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    # Application configuration
    app_name: str = "Varyx"
    app_version: str = "0.1.0"

    # Flagsmith configuration
    flagsmith_environment_key: str = ""
    flagsmith_project_id: int = 0

    # Experiment configuration
    experiment_feature_name: str = "prompt_strategy"

    # LLM configuration
    llm_api_key: str = ""
    llm_base_url: str = "http://127.0.0.1:31415/v1"
    llm_model: str = "auto"
    llm_temperature: float = 0.0

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()