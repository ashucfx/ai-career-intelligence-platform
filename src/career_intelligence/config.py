"""Environment based application configuration."""
from functools import lru_cache
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")
    openai_api_key: SecretStr | None = None
    openai_model_name: str = "gpt-4o-mini"
    serper_api_key: SecretStr | None = None
    request_timeout_seconds: float = 15.0
    max_document_bytes: int = 10_000_000
    max_job_text_chars: int = 100_000


@lru_cache
def get_settings() -> Settings:
    # Streamlit Community Cloud exposes values through st.secrets, not process env.
    values = {}
    try:
        import streamlit as st
        for key in ("OPENAI_API_KEY", "OPENAI_MODEL_NAME", "SERPER_API_KEY", "REQUEST_TIMEOUT_SECONDS", "MAX_DOCUMENT_BYTES", "MAX_JOB_TEXT_CHARS"):
            if key in st.secrets:
                values[key.lower()] = st.secrets[key]
    except Exception:
        # Accessing st.secrets outside an initialized Streamlit app may raise.
        pass
    return Settings(**values)
