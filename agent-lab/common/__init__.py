import os
import sys
import threading
import time
from contextlib import contextmanager
from pathlib import Path
from openai import OpenAI

OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
DEFAULT_MODEL = "nvidia/nemotron-3.5-lightning:free"


def _load_env_file() -> None:
    """Parse key=value pairs from .env files located in agent-lab or repo root."""
    search_paths = [
        Path(__file__).resolve().parent.parent / ".env",  # agent-lab/.env
        Path(__file__).resolve().parent.parent.parent / ".env",  # repo-root/.env
        Path.cwd() / ".env",  # current working directory .env
    ]
    for env_path in search_paths:
        if env_path.is_file():
            try:
                for line in env_path.read_text(encoding="utf-8").splitlines():
                    line = line.strip()
                    if not line or line.startswith("#") or "=" not in line:
                        continue
                    key, _, val = line.partition("=")
                    key = key.strip()
                    val = val.strip().strip("'\"")
                    if key and key not in os.environ:
                        os.environ[key] = val
            except Exception:
                pass


_load_env_file()


def get_api_key() -> str:
    """Retrieve OPENROUTER_API_KEY from .env file or environment."""
    _load_env_file()
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        print("Error: OPENROUTER_API_KEY is not set.", file=sys.stderr)
        print("Add it to `agent-lab/.env` (see `.env.example`) or export it in your shell:", file=sys.stderr)
        print("  export OPENROUTER_API_KEY='sk-or-v1-...'", file=sys.stderr)
        sys.exit(1)
    return api_key


def get_client() -> OpenAI:
    """Return an OpenAI client configured for OpenRouter."""
    return OpenAI(
        base_url=OPENROUTER_BASE_URL,
        api_key=get_api_key(),
    )


class Loader:
    """Console loading indicator (dots progression: Thinking. -> Thinking.. -> Thinking...)."""

    def __init__(self, message: str = "Thinking"):
        self.message = message
        self._stop_event = threading.Event()
        self._thread: threading.Thread | None = None

    def _animate(self) -> None:
        dots = [".", "..", "...", "...."]
        i = 0
        while not self._stop_event.is_set():
            sys.stdout.write(f"\r{self.message}{dots[i % len(dots)]}    ")
            sys.stdout.flush()
            time.sleep(0.3)
            i += 1
        sys.stdout.write("\r" + " " * (len(self.message) + 10) + "\r")
        sys.stdout.flush()

    def start(self) -> None:
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._animate, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        if self._thread:
            self._stop_event.set()
            self._thread.join()

    def __enter__(self):
        self.start()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.stop()


@contextmanager
def loading(message: str = "Thinking"):
    """Context manager for loading indicator: with loading('Thinking'): ..."""
    loader = Loader(message)
    with loader:
        yield
