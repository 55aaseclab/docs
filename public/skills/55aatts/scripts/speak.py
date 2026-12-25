#!/usr/bin/env python3
"""Generate or retrieve a WAV segment through the 55AA speech task API."""

import argparse
import base64
import io
import json
import os
from pathlib import Path
import re
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener
import wave

try:
    import tomllib
except ImportError:
    tomllib = None


GATEWAY = "https://llm.55aaseclab.com"
TASKS_PATH = "/v1/tasks"
TASK_ID_PATTERN = re.compile(r"task_[A-Za-z0-9]{32}")
REQUEST_TIMEOUT = 30
POLL_INTERVAL = 5
WAIT_TIMEOUT = 90 * 60
MAX_JSON_BYTES = 64 * 1024
MAX_WAV_BYTES = 32 * 1024 * 1024
MAX_REFERENCE_BYTES = 1024 * 1024
PENDING_STATUSES = {"NOT_START", "SUBMITTED", "QUEUED", "IN_PROGRESS"}


def gateway_key(token, base=GATEWAY):
    if not isinstance(token, str) or not isinstance(base, str):
        return None
    if base.rstrip("/") not in (GATEWAY, f"{GATEWAY}/v1"):
        return None
    token = token.strip()
    if token in ("", "paseo-local") or any(char.isspace() for char in token):
        return None
    return token


def read_config(path, parse):
    try:
        document = parse(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return document if isinstance(document, dict) else {}


def codex_key():
    if tomllib is None:
        return None
    config_dir = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
    config = read_config(config_dir / "config.toml", tomllib.loads)
    providers = config.get("model_providers")
    if not isinstance(providers, dict):
        return None
    provider_ids = (config.get("model_provider"), "llm.55aaseclab")
    for provider_id in provider_ids:
        provider = providers.get(provider_id) if isinstance(provider_id, str) else None
        if not isinstance(provider, dict):
            continue
        env_key = provider.get("env_key")
        token = provider.get("experimental_bearer_token")
        if not token and isinstance(env_key, str):
            token = os.environ.get(env_key)
        key = gateway_key(token, provider.get("base_url"))
        if key:
            return key
    return None


def opencode_key():
    config_dir = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    path = config_dir / "opencode" / "opencode.json"
    config = read_config(path, json.loads)
    providers = config.get("provider")
    if not isinstance(providers, dict):
        return None
    provider = providers.get("llm.55aaseclab")
    if not isinstance(provider, dict):
        return None
    options = provider.get("options")
    if not isinstance(options, dict):
        return None
    token = options.get("apiKey")
    if isinstance(token, str) and token.startswith("{env:") and token.endswith("}"):
        token = os.environ.get(token[5:-1])
    return gateway_key(token, options.get("baseURL"))


def claude_key():
    key = gateway_key(
        os.environ.get("ANTHROPIC_AUTH_TOKEN"), os.environ.get("ANTHROPIC_BASE_URL")
    )
    if key:
        return key
    config_dir = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")
    config = read_config(config_dir / "settings.json", json.loads)
    env = config.get("env")
    if isinstance(env, dict):
        return gateway_key(env.get("ANTHROPIC_AUTH_TOKEN"), env.get("ANTHROPIC_BASE_URL"))
    return None


def find_key():
    return (
        gateway_key(os.environ.get("AA55_API_KEY"))
        or gateway_key(os.environ.get("55AA_API_KEY"))
        or codex_key()
        or opencode_key()
        or claude_key()
    )


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, response, code, message, headers, new_url):
        return None


def gateway_request(path, token, max_bytes, payload=None):
    body = None if payload is None else json.dumps(payload, ensure_ascii=False).encode("utf-8")
    request = Request(
        GATEWAY + path,
        data=body,
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
    )
    try:
        with build_opener(NoRedirect()).open(request, timeout=REQUEST_TIMEOUT) as response:
            data = response.read(max_bytes + 1)
    except HTTPError as error:
        retry_after = error.headers.get("Retry-After", "")
        message = f"55AA speech task request failed (HTTP {error.code})."
        if error.code == 429 and retry_after.isascii() and retry_after.isdecimal():
            message += f" Retry after {retry_after} seconds."
        error.close()
        raise ValueError(message) from None
    except (URLError, OSError):
        raise ValueError("Could not complete the HTTPS request to the 55AA gateway.") from None
    if len(data) > max_bytes:
        raise ValueError("The 55AA gateway response exceeded the size limit.")
    return data


def task_json(path, token, payload=None):
    data = gateway_request(path, token, MAX_JSON_BYTES, payload)
    try:
        response = json.loads(data)
    except ValueError:
        raise ValueError("The 55AA gateway did not return a readable task response.") from None
    if not isinstance(response, dict):
        raise ValueError("The 55AA gateway did not return a task object.")
    return response


def encode_reference(path):
    with path.open("rb") as reference:
        data = reference.read(MAX_REFERENCE_BYTES + 1)
    if len(data) > MAX_REFERENCE_BYTES:
        raise ValueError("The reference WAV must be at most 1 MiB.")
    try:
        with wave.open(io.BytesIO(data), "rb") as audio:
            rate = audio.getframerate()
            frames = audio.getnframes()
            if (
                audio.getnchannels() != 1
                or audio.getsampwidth() != 2
                or not 16_000 <= rate <= 48_000
                or not 3 * rate <= frames <= 10 * rate
            ):
                raise ValueError("Use a 3–10 second mono PCM16 WAV at 16–48 kHz.")
            if len(audio.readframes(frames)) != frames * 2:
                raise ValueError("The reference WAV is truncated.")
    except (wave.Error, EOFError):
        raise ValueError("The reference must be a readable PCM16 WAV.") from None
    return base64.b64encode(data).decode("ascii")


def submit_task(text, voice, instructions, token, reference=None, reference_text=None):
    payload = {
        "model": "cosyvoice3",
        "input": text,
        "voice": voice,
        "response_format": "wav",
    }
    if instructions:
        payload["instructions"] = instructions
    if reference is not None:
        payload["reference_audio"] = encode_reference(reference)
        if reference_text:
            payload["reference_text"] = reference_text
    response = task_json(f"{TASKS_PATH}/cosyvoice3", token, payload)
    task_id = response.get("task_id")
    if not isinstance(task_id, str) or not TASK_ID_PATTERN.fullmatch(task_id):
        raise ValueError("The 55AA gateway did not return a valid speech task ID.")
    return task_id


def fetch_wav(task_id, token):
    task_path = f"{TASKS_PATH}/{task_id}"
    deadline = time.monotonic() + WAIT_TIMEOUT
    previous_status = None
    while time.monotonic() < deadline:
        response = task_json(task_path, token)
        if response.get("task_id") != task_id:
            raise ValueError("The 55AA gateway returned a different speech task ID.")
        status = response.get("status")
        if status == "SUCCESS":
            # Build the content path locally and send credentials only to the gateway.
            return gateway_request(f"{task_path}/artifacts/audio/content", token, MAX_WAV_BYTES)
        if status == "FAILURE":
            raise ValueError("The speech task failed. See its details in Task Logs.")
        if not isinstance(status, str) or status not in PENDING_STATUSES:
            raise ValueError("The 55AA gateway returned an unknown speech task status.")
        if status != previous_status:
            print(f"{task_id} {status}", file=sys.stderr, flush=True)
            previous_status = status
        time.sleep(POLL_INTERVAL)
    raise ValueError("Stopped waiting for the speech task after 90 minutes.")


def wav_duration(data):
    try:
        with wave.open(io.BytesIO(data), "rb") as audio:
            frames = audio.getnframes()
            if (
                audio.getnchannels() != 1
                or audio.getframerate() != 24000
                or audio.getsampwidth() != 2
                or frames == 0
            ):
                raise ValueError("Expected a nonempty 24 kHz mono PCM16 WAV response.")
            if len(audio.readframes(frames)) != frames * audio.getsampwidth():
                raise ValueError("The gateway returned a truncated WAV response.")
            return frames / audio.getframerate()
    except (wave.Error, EOFError):
        raise ValueError("The gateway did not return a readable WAV file.") from None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", type=Path, help="UTF-8 narration file")
    parser.add_argument("output", type=Path, help="New .wav file")
    parser.add_argument("--task-id", help="Wait for and download an existing task")
    parser.add_argument("--voice", choices=("demo", "demo-alt"))
    parser.add_argument("--instructions", help="Delivery directions")
    parser.add_argument("--reference", type=Path, help="Authorized reference WAV")
    parser.add_argument("--reference-text", help="Exact words spoken in the reference WAV")
    args = parser.parse_args()

    if (args.input is None) == (args.task_id is None):
        parser.error("Provide a narration file or --task-id.")
    if args.task_id is not None:
        if not TASK_ID_PATTERN.fullmatch(args.task_id):
            parser.error("Use a valid speech task ID.")
        if any(value is not None for value in (
            args.voice, args.instructions, args.reference, args.reference_text
        )):
            parser.error("Voice, instructions, and reference settings apply to new tasks.")
    if args.reference is not None:
        if args.voice == "demo-alt":
            parser.error("Choose demo or omit --voice when using a reference WAV.")
        if (args.reference_text is None) == (args.instructions is None):
            parser.error("Provide exactly one of --reference-text or --instructions.")
        reference_prompt = args.reference_text if args.instructions is None else args.instructions
        if not reference_prompt.strip():
            parser.error("Use a nonblank reference transcript or delivery instruction.")
        if args.reference_text and (
            len(args.reference_text) > 300 or "\x00" in args.reference_text
        ):
            parser.error("Use a reference transcript of at most 300 Unicode characters.")
    elif args.reference_text is not None:
        parser.error("Provide --reference with --reference-text.")

    task_id = args.task_id
    try:
        if args.output.suffix.lower() != ".wav":
            parser.error("Use a .wav output path.")
        if args.output.exists():
            parser.error("The output file already exists. Choose a new path.")
        args.output.parent.mkdir(parents=True, exist_ok=True)
        token = find_key()
        if not token:
            parser.error("Set AA55_API_KEY to a 55AA API key in the audio group.")
        if args.input is not None:
            text = args.input.read_text(encoding="utf-8")
            if not text.strip() or len(text) > 1000 or "\x00" in text:
                parser.error("Use nonblank narration of at most 1,000 Unicode characters.")
            if args.instructions and (len(args.instructions) > 300 or "\x00" in args.instructions):
                parser.error("Use delivery instructions of at most 300 Unicode characters.")
            task_id = submit_task(
                text,
                args.voice or "demo",
                args.instructions,
                token,
                args.reference,
                args.reference_text,
            )
        print(f"Speech task ID: {task_id}", file=sys.stderr, flush=True)
        audio = fetch_wav(task_id, token)
        duration = wav_duration(audio)
        with args.output.open("xb") as output:
            output.write(audio)
    except (OSError, ValueError, KeyboardInterrupt) as error:
        message = str(error) or "Stopped waiting."
        if task_id:
            message += f"\nTask ID: {task_id}. Use --task-id to check or retrieve it."
        else:
            message += "\nIf submission was interrupted, check Task Logs before submitting again."
        parser.exit(1, f"{message}\n")

    print(f"{args.output} — {duration:.6f} s")


if __name__ == "__main__":
    main()
