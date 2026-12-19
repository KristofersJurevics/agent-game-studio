#!/usr/bin/env python3
"""This computer's settings for the kit.

They live in kit.local.json beside this file. That file is gitignored: it holds
paths and choices that belong to one machine, so they never reach the repo.
Copy kit.local.example.json to kit.local.json and edit it. Every key is
optional; a missing file means every default.

    projects_dir   where game repos are created and looked for
                   (default: the folder that holds the kit)
    harness        what runs the agents: "openbot", "command" or "none"
                   (default: "openbot"; see README, "Harnesses")
    shared_dir     scratch and handoff folders, one per game, outside any repo
                   (default: ~/OpenBot/Shared for the openbot harness,
                   otherwise <projects_dir>/_studio-shared)
    provider       which column of models.json the roles' model tiers come from
                   (default: models.json's default_provider)
    models         tier -> model id, overriding models.json for this machine,
                   e.g. {"standard": "some-cheaper-model"}

    py -3 kit_config.py        print the settings in effect
"""
import json
import os
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent
LOCAL = KIT / "kit.local.json"
HARNESSES = ("openbot", "command", "none")


def _path(value):
    return Path(os.path.expandvars(os.path.expanduser(str(value)))).resolve()


def load():
    """The settings in effect, with defaults filled in. Raises ValueError on a bad file."""
    raw = {}
    if LOCAL.exists():
        try:
            raw = json.loads(LOCAL.read_text(encoding="utf-8-sig"))
        except json.JSONDecodeError as e:
            raise ValueError(f"{LOCAL} is not valid JSON: {e}")
        if not isinstance(raw, dict):
            raise ValueError(f"{LOCAL} must hold one JSON object.")
    harness = str(raw.get("harness") or "openbot").lower()
    if harness not in HARNESSES:
        raise ValueError(f'"harness" in {LOCAL.name} must be one of: {", ".join(HARNESSES)}.')
    projects = _path(raw.get("projects_dir") or KIT.parent)
    if raw.get("shared_dir"):
        shared = _path(raw["shared_dir"])
    elif harness == "openbot":
        shared = Path.home() / "OpenBot" / "Shared"
    else:
        shared = projects / "_studio-shared"
    models = raw.get("models") or {}
    if not isinstance(models, dict):
        raise ValueError(f'"models" in {LOCAL.name} must be an object of tier to model id.')
    return {"projects_dir": projects, "harness": harness, "shared_dir": shared,
            "provider": str(raw.get("provider") or ""), "models": models}


def resolve_models(cfg, provider=""):
    """(provider, {tier: model id}) from models.json, with this machine's overrides on top."""
    spec = json.loads((KIT / "models.json").read_text(encoding="utf-8"))
    provider = provider or cfg["provider"] or spec.get("default_provider", "")
    if provider not in spec.get("providers", {}):
        raise ValueError(f'models.json has no provider "{provider}". It has: '
                         + ", ".join(sorted(spec.get("providers", {}))) + ".")
    tiers = dict(spec["providers"][provider])
    tiers.update({k: v for k, v in cfg["models"].items() if v})
    return provider, tiers


if __name__ == "__main__":
    try:
        c = load()
        provider, tiers = resolve_models(c)
    except ValueError as e:
        print(json.dumps({"ok": False, "message": str(e)}, indent=2))
        sys.exit(1)
    print(json.dumps({"ok": True, "local_file": str(LOCAL) if LOCAL.exists() else None,
                      "projects_dir": str(c["projects_dir"]), "harness": c["harness"],
                      "shared_dir": str(c["shared_dir"]), "provider": provider, "models": tiers}, indent=2))
