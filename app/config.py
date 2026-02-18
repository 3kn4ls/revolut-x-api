from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    revolut_x_api_key: str = ""
    revolut_x_private_key_path: str = "./private.pem"
    revolut_x_base_url: str = "https://app.revolut.com"
    log_level: str = "INFO"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
