"""Validated application configuration."""
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="FORGE_", env_file=".env", extra="ignore")

    database_url: str = "sqlite+aiosqlite:///./forge.db"
    target_url: str = "https://www.mysite.com"
    browser_headless: bool = False
    browser_profile: str = "./.forge-browser-profile"
    max_steps: int = Field(default=24, ge=1, le=200)
    step_timeout_seconds: int = Field(default=90, ge=5, le=600)
    run_timeout_seconds: int = Field(default=1800, ge=30, le=86400)
    max_retries: int = Field(default=2, ge=0, le=5)
    continue_phrases: str = "continue,carry on,more"
    stop_phrases: str = "task complete,final answer"
    site_input_selector: str = ""
    site_send_selector: str = ""
    site_response_selector: str = ""
    site_new_chat_selector: str = ""

    @property
    def continuations(self) -> tuple[str, ...]:
        return tuple(x.strip().casefold() for x in self.continue_phrases.split(",") if x.strip())

    @property
    def stop_signals(self) -> tuple[str, ...]:
        return tuple(x.strip().casefold() for x in self.stop_phrases.split(",") if x.strip())
