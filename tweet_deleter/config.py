import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()

# maps each setting field to the environment variable that provides it.
_ENV_VARS = {"client_id": "TWITTER_CLIENT_ID", "client_secret": "TWITTER_CLIENT_SECRET", "redirect_uri": "TWITTER_REDIRECT_URI", "bearer_token": "TWITTER_BEARER_TOKEN"}


class SettingsError(RuntimeError):
    def __init__(self, missing):
        self.missing = missing
        super().__init__("Missing required environment variables: " + ", ".join(missing))


@dataclass(frozen=True)
class Settings:
    client_id: str
    client_secret: str
    redirect_uri: str
    bearer_token: str


def load_settings():
    values = {field: os.environ.get(env_var) for field, env_var in _ENV_VARS.items()}

    missing = [env_var for field, env_var in _ENV_VARS.items() if not values[field]]

    if missing:
        raise SettingsError(missing)

    return Settings(**values)
