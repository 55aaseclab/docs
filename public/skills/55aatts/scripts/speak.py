#!/usr/bin/env python3
"""Generate one WAV segment using the published 55AA speech endpoint."""

import argparse
import io
import json
import os
from pathlib import Path
import sys
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener
import wave

try:
    import tomllib
except ImportError:
    tomllib = None


GATEWAY = "https://llm.55aaseclab.com"
SPEECH_URL = f"{GATEWAY}/v1/audio/speech"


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


def synthesize(text, voice, instructions, token):
    payload = {
        "model": "cosyvoice3",
        "input": text,
        "voice": voice,
        "response_format": "wav",
    }
    if instructions:
        payload["instructions"] = instructions
    request = Request(
        SPEECH_URL,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
    )
    try:
        with build_opener(NoRedirect()).open(request, timeout=600) as response:
            return response.read()
    except HTTPError as error:
        retry_after = error.headers.get("Retry-After", "")
        message = f"55AA speech request failed (HTTP {error.code})."
        if error.code == 429 and retry_after.isascii() and retry_after.isdecimal():
            message += f" Retry after {retry_after} seconds."
        error.close()
        raise ValueError(message) from None
    except (URLError, OSError):
        raise ValueError("Could not complete the HTTPS request to the 55AA gateway.") from None


def wav_duration(data):
    try:
        with wave.open(io.BytesIO(data), "rb") as audio:
            frames = audio.getnframes()
            if audio.getnchannels() != 1 or audio.getframerate() != 24000 or frames == 0:
                raise ValueError("Expected a nonempty 24 kHz mono WAV response.")
            if len(audio.readframes(frames)) != frames * audio.getsampwidth():
                raise ValueError("The gateway returned a truncated WAV response.")
            return frames / audio.getframerate()
    except (wave.Error, EOFError):
        raise ValueError("The gateway did not return a readable WAV file.") from None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="UTF-8 narration file")
    parser.add_argument("output", type=Path, help="New .wav file")
    parser.add_argument("--voice", choices=("demo", "demo-alt"), default="demo")
    parser.add_argument("--instructions", help="Optional delivery directions")
    args = parser.parse_args()

    try:
        text = args.input.read_text(encoding="utf-8")
        if not text.strip() or len(text) > 1000:
            parser.error("Input must contain text and be at most 1,000 Unicode scalar values.")
        if args.output.suffix.lower() != ".wav":
            parser.error("Use a .wav output path.")
        if args.output.exists():
            parser.error("The output file already exists. Choose a new path.")
        token = find_key()
        if not token:
            parser.error("Set AA55_API_KEY to an existing 55AA gateway credential.")
        audio = synthesize(text, args.voice, args.instructions, token)
        duration = wav_duration(audio)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("xb") as output:
            output.write(audio)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")

    print(f"{args.output} — {duration:.6f} s")


if __name__ == "__main__":
    main()
