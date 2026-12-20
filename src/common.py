"""Shared helpers used by every script.

- check_setup():   stops early, in plain language, if setup is incomplete
- get_client():    the real Claude client, or a free stand-in for --dry-run
- ask_json():      sends one request whose reply must be JSON in a set shape (the grader)
- ask():           sends one request to Claude and returns the reply text,
                   token counts, and whether the reply was cut off
- file helpers:    read and write .jsonl / .json files (always UTF-8)
"""

from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

import config

# Windows terminals sometimes can't print math symbols; replace them instead of crashing.
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except AttributeError:
    pass


# --- Setup checks ------------------------------------------------------------

def check_setup(dry_run: bool = False) -> None:
    """Stop with a clear message if Python, .gitignore or the API key isn't ready."""
    if sys.version_info < config.MIN_PYTHON:
        needed = ".".join(str(n) for n in config.MIN_PYTHON)
        sys.exit(
            f"This project needs Python {needed} or newer; you have {sys.version.split()[0]}.\n"
            "Install a newer Python from python.org, then delete the .venv folder and create it again."
        )

    _check_env_file_is_ignored()

    if dry_run:
        return

    _load_env_file()
    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit(
            "No API key found.\n"
            "1. Copy .env.example to a new file named .env\n"
            "2. Paste your key right after ANTHROPIC_API_KEY=\n"
            "3. Save the file and run this again.\n"
            "To test without a key or cost, add --dry-run to the command."
        )


def _check_env_file_is_ignored() -> None:
    """Refuse to run if a .env file exists but .gitignore wouldn't keep it off GitHub."""
    env_file = config.REPO_ROOT / ".env"
    gitignore = config.REPO_ROOT / ".gitignore"
    if not env_file.exists():
        return
    ignored = False
    if gitignore.exists():
        lines = [line.strip() for line in gitignore.read_text(encoding="utf-8").splitlines()]
        ignored = ".env" in lines or "/.env" in lines
    if not ignored:
        sys.exit(
            "STOP: your .env file (which holds your API key) is not listed in .gitignore,\n"
            "so it could be uploaded to GitHub. Open .gitignore, add a line that says .env,\n"
            "save it, and run this again."
        )


def _load_env_file() -> None:
    from dotenv import load_dotenv

    load_dotenv(config.REPO_ROOT / ".env")


# --- Talking to Claude -------------------------------------------------------

def get_client(dry_run: bool = False):
    """Return the real Claude client, or a free stand-in when dry_run is True."""
    if dry_run:
        return FakeClient()
    from anthropic import Anthropic

    # The SDK retries rate limits and server hiccups on its own; allow a few more tries.
    return Anthropic(max_retries=4)


def ask(client, model: str, messages: list[dict], system: str | None = None,
        max_tokens: int = 600) -> dict:
    """Send one request and return the reply text plus token counts.

    Stops the whole run, with a plain explanation, for problems that retrying won't fix
    (bad key, no credits, wrong model name). Other errors are raised for the script to log.
    """
    request = {"model": model, "max_tokens": max_tokens, "messages": messages}
    if system:
        request["system"] = system

    try:
        response = client.messages.create(**request)
    except Exception as error:  # noqa: BLE001 - we sort the error below
        _stop_if_unfixable(error, model)
        raise

    text = "".join(block.text for block in response.content if block.type == "text")
    return {
        "text": text,
        "model": response.model,
        "input_tokens": response.usage.input_tokens,
        "output_tokens": response.usage.output_tokens,
        # "max_tokens" means the reply hit the length limit and was cut off
        "stop_reason": getattr(response, "stop_reason", None),
    }


def ask_json(client, model: str, messages: list[dict], schema: dict,
             system: str | None = None, max_tokens: int = 2000) -> dict:
    """Send one request whose reply must be JSON in the shape `schema` describes.

    Uses structured outputs (output_config.format), so the grader returns scores in the
    same shape every time. Returns the parsed JSON as a dict, plus token counts.
    """
    request = {"model": model, "max_tokens": max_tokens, "messages": messages,
               "output_config": {"format": {"type": "json_schema", "schema": schema}}}
    if system:
        request["system"] = system

    try:
        response = client.messages.create(**request)
    except Exception as error:  # noqa: BLE001 - we sort the error below
        _stop_if_unfixable(error, model)
        raise

    stop_reason = getattr(response, "stop_reason", None)
    text = "".join(block.text for block in response.content if block.type == "text")
    if stop_reason != "end_turn":
        # A reply cut off by the length limit, or a refusal, may not be valid JSON
        raise RuntimeError(f"Reply ended early (stop reason: {stop_reason}).")
    return {
        "fields": json.loads(text),
        "model": response.model,
        "input_tokens": response.usage.input_tokens,
        "output_tokens": response.usage.output_tokens,
        "stop_reason": stop_reason,
    }


def _stop_if_unfixable(error: Exception, model: str) -> None:
    try:
        import anthropic
    except ImportError:
        return
    message = str(error).lower()
    if isinstance(error, anthropic.AuthenticationError):
        sys.exit("Claude rejected the API key. Check the key in your .env file (no spaces or quotes).")
    if isinstance(error, anthropic.PermissionDeniedError):
        sys.exit("This API key isn't allowed to make that request. Check the key's workspace in the Claude Console.")
    if isinstance(error, anthropic.NotFoundError):
        sys.exit(f"Model '{model}' wasn't found. Check the model names in src/config.py.")
    if isinstance(error, anthropic.BadRequestError) and "credit" in message:
        sys.exit("Your API credit balance is too low. Add credits in the Claude Console, then rerun.")


def estimate_cost(model: str, input_tokens: int, output_tokens: int) -> float | None:
    """Dollar estimate from the price table in config.py (None if the model isn't listed)."""
    prices = config.PRICES.get(model)
    if not prices:
        return None
    return input_tokens / 1_000_000 * prices[0] + output_tokens / 1_000_000 * prices[1]


class FakeClient:
    """A free stand-in for Claude, used with --dry-run. It never calls the internet."""

    def __init__(self) -> None:
        self.messages = SimpleNamespace(create=self._create)

    def _create(self, model: str, max_tokens: int, messages: list[dict], system: str | None = None,
                output_config: dict | None = None):
        if output_config:
            # Stand-in for the grader: every criterion scored 1
            schema = output_config["format"]["schema"]
            fields = {name: {"evidence": "(dry run)", "reason": "(dry run)", "score": 1}
                      for name in schema["properties"]}
            return SimpleNamespace(
                model=f"{model} (dry run)",
                stop_reason="end_turn",
                content=[SimpleNamespace(type="text", text=json.dumps(fields))],
                usage=SimpleNamespace(input_tokens=0, output_tokens=0),
            )
        turn = sum(1 for m in messages if m["role"] == "user")
        text = (
            f"[Dry-run reply #{turn} from a stand-in, not Claude.] "
            "What do you notice about the first step? <answer>DRY-RUN</answer>"
        )
        return SimpleNamespace(
            model=f"{model} (dry run)",
            stop_reason="end_turn",
            content=[SimpleNamespace(type="text", text=text)],
            usage=SimpleNamespace(input_tokens=0, output_tokens=0),
        )


# --- Problems ----------------------------------------------------------------

def format_problem(item: dict) -> str:
    """Problem text plus numbered choices, the way it appears on the exam."""
    text = item["problem_text"].strip()
    choices = item.get("choices") or {}
    if choices:
        text += "\n\n" + "\n".join(f"({number}) {choice}" for number, choice in choices.items())
    return text


# --- Files -------------------------------------------------------------------

def read_jsonl(path: Path) -> list[dict]:
    """Read a .jsonl file (one JSON object per line). Blank lines are skipped."""
    path = Path(path)
    if not path.exists():
        sys.exit(f"File not found: {path}")
    records = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            records.append(json.loads(line))
        except json.JSONDecodeError as error:
            sys.exit(f"Line {line_number} of {path.name} isn't valid JSON: {error.msg}")
    return records


def write_jsonl(path: Path, records: list[dict]) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as file:
        for record in records:
            file.write(json.dumps(record, ensure_ascii=False) + "\n")


def write_json(path: Path, data: dict) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def read_text(path: Path) -> str:
    path = Path(path)
    if not path.exists():
        sys.exit(f"File not found: {path}")
    return path.read_text(encoding="utf-8")


def log_error(message: str) -> None:
    """Add a timestamped line to results/errors.log."""
    config.ERROR_LOG.parent.mkdir(parents=True, exist_ok=True)
    with config.ERROR_LOG.open("a", encoding="utf-8") as file:
        file.write(f"{now_iso()}  {message}\n")


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")
