#!/usr/bin/env python3
"""Check 55AA image model access or send a scoped image request."""

import argparse
import base64
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

try:
    import tomllib
except ImportError:
    tomllib = None


GATEWAY = "https://llm.55aaseclab.com"
WORKSPACE_GATEWAY = "http://127.0.0.1:6769"
WORKSPACE_CLIENT = "paseo-local"
DEFAULT_MODEL = "gpt-image-2"


def gateway_key(token, base=GATEWAY):
    if not isinstance(token, str) or not isinstance(base, str):
        return None
    if base.rstrip("/") not in (GATEWAY, f"{GATEWAY}/v1"):
        return None
    token = token.strip()
    if token in ("", WORKSPACE_CLIENT) or any(char.isspace() for char in token):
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


def select_gateway():
    key = os.environ.get("AA55_API_KEY")
    if (
        key == WORKSPACE_CLIENT
        and os.environ.get("AA55_GATEWAY_BASE_URL") == WORKSPACE_GATEWAY
    ):
        return WORKSPACE_GATEWAY, WORKSPACE_CLIENT
    key = find_key()
    if not key:
        raise ValueError("Set AA55_API_KEY locally to a 55AA API key that can access image models.")
    return GATEWAY, key


def request(gateway, endpoint, options=(), timeout=300):
    origin, key = gateway
    if any(not 33 <= ord(char) <= 126 for char in key):
        raise ValueError("The configured 55AA key contains invalid characters.")
    credential = key.replace("\\", "\\\\").replace('"', '\\"')
    # Disable user curl config and pass the credential privately over stdin.
    cmd = ["curl", "-q", "--fail", "--silent", "--show-error", "--config", "-",
           "--max-time", str(timeout), "--url", origin + "/v1" + endpoint]
    if origin == WORKSPACE_GATEWAY:
        cmd += ["--noproxy", "*"]
    cmd += options
    result = subprocess.run(
        cmd,
        input=f'header = "Authorization: Bearer {credential}"\n'.encode("ascii"),
        check=False,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    if result.returncode:
        # Curl's error line or the upstream response may contain private data.
        http = re.search(rb"returned error: ([1-5][0-9]{2})", result.stderr)
        if http:
            raise ValueError(f"The 55AA gateway returned HTTP {http[1].decode()}.")
        raise ValueError(f"Could not complete the gateway request (curl {result.returncode}).")
    return result.stdout


def check_gateway(gateway, model):
    hosted = gateway[0] == WORKSPACE_GATEWAY
    environment = "hosted Paseo workspace" if hosted else "standalone"
    try:
        response = json.loads(request(gateway, "/models", timeout=15))
        if not isinstance(response, dict) or not isinstance(response.get("data"), list):
            raise ValueError("The gateway did not return a model list.")
        if not any(isinstance(row, dict) and row.get("id") == model for row in response["data"]):
            raise ValueError(f"The gateway did not list {model} for this credential.")
    except ValueError as error:
        raise ValueError(f"Image check failed in {environment}. {error}") from None
    print(f"Ready for {model} in {environment}. Gateway model access verified.")


def file_form(field, path):
    if not path.is_file():
        raise ValueError(f"Choose a readable file for {field}.")
    path_value = str(path.resolve()).replace("\\", "\\\\").replace('"', '\\"')
    return f'{field}=@"{path_value}"'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check model access without generating")
    parser.add_argument("--model", default=DEFAULT_MODEL, help="Image model to check or use for edits")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--generate", type=Path, metavar="JSON", help="Generation request JSON file")
    mode.add_argument("--edit", action="store_true", help="Send a multipart edit request")
    parser.add_argument("--image", type=Path, action="append", default=[], help="Input image for an edit")
    parser.add_argument("--mask", type=Path, help="Optional mask for an edit")
    parser.add_argument("--field", action="append", default=[], help="Edit field in name=value form")
    parser.add_argument("--output", type=Path, help="Save a single image to a new file")
    args = parser.parse_args()

    if sum((args.check, args.generate is not None, args.edit)) != 1:
        parser.error("Select one of --check, --generate, or --edit.")
    if not args.edit and (args.image or args.mask or args.field):
        parser.error("Image, mask, and field apply to edits.")
    if args.check and args.output:
        parser.error("Output applies to generation and edit requests.")
    if not shutil.which("curl"):
        parser.exit(1, "Install curl to use 55aaimagegen.\n")
    try:
        gateway = select_gateway()
        if args.check:
            check_gateway(gateway, args.model)
            return
        if args.output and args.output.exists():
            raise ValueError("Choose a new output file.")
        if args.generate:
            if not args.generate.is_file():
                raise ValueError("Choose a readable generation JSON file.")
            response = request(gateway, "/images/generations", [
                "--header", "Content-Type: application/json",
                "--data-binary", f"@{args.generate.resolve()}",
            ])
        else:
            if not 1 <= len(args.image) <= 16:
                raise ValueError("Provide 1–16 input images for an edit.")
            options = ["--form-string", f"model={args.model}"]
            for field in args.field:
                name, sep, _ = field.partition("=")
                if not sep or not re.fullmatch(r"[a-z][a-z0-9_]*", name) or name in {"model", "image", "mask"}:
                    raise ValueError("Use --model, --image, --mask, or --field name=value.")
                options.extend(("--form-string", field))
            for image in args.image:
                options.extend(("--form", file_form("image", image)))
            if args.mask:
                options.extend(("--form", file_form("mask", args.mask)))
            response = request(gateway, "/images/edits", options)
        try:
            document = json.loads(response)
        except ValueError:
            raise ValueError("The gateway returned unreadable image data.") from None
        data = document.get("data") if isinstance(document, dict) else None
        if not isinstance(data, list) or not data:
            raise ValueError("The gateway did not return image data.")
        if args.output and len(data) != 1:
            raise ValueError("A single output path requires one returned image.")
        for item in data:
            encoded = item.get("b64_json") if isinstance(item, dict) else None
            if not isinstance(encoded, str) or not encoded:
                raise ValueError("The gateway returned an empty image.")
            try:
                decoded = base64.b64decode(encoded, validate=True)
            except ValueError:
                raise ValueError("The gateway returned invalid Base64 image data.") from None
            if not decoded:
                raise ValueError("The gateway returned an empty image.")
        if args.output:
            with args.output.open("xb") as output:
                output.write(decoded)
        else:
            sys.stdout.buffer.write(response)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
