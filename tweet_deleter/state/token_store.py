import json
from pathlib import Path


class TokenStore:
    _PATH = Path(__file__).resolve().parents[2] / ".token.json"

    @classmethod
    def save(cls, token):
        cls._PATH.write_text(json.dumps(token), encoding="utf-8")

    @classmethod
    def load(cls):
        if not cls._PATH.exists():
            return None

        return json.loads(cls._PATH.read_text(encoding="utf-8"))

    @classmethod
    def clear(cls):
        cls._PATH.unlink(missing_ok=True)
