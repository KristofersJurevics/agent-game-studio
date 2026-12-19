#!/usr/bin/env python3
"""Create a new game repo from the StudioKit scaffold.

    py -3 new_game.py <slug> --name "Game Name" [--description "..."] [--dest <folder>]
                      [--pitch <pitch.md>] [--no-godot-check]

  slug    lowercase words joined by hyphens, e.g. lantern-shift. Used for the
          team's channel, routine names and the shared folder.
  --name  the game's display name. The repo folder is the name in PascalCase
          (Lantern Shift -> LanternShift), created under --dest (default:
          projects_dir from kit.local.json, else the folder that holds the kit).

Godot: the scaffold's run.cmd finds Godot 4.7 through the GODOT_DIR environment
variable (or GODOT and GODOT_CONSOLE). Set it before the first game; see README.

Copies scaffold/, fills in the {{PLACEHOLDERS}}, runs `git init -b main`, points
git at the versioned hooks, and makes the first commit. It does not create a
GitHub remote: that is the designer's approval, in the spin-up conversation.

Prints one JSON object describing what was made. Exit code 1 on any refusal.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import kit_config

KIT = Path(__file__).resolve().parent
SCAFFOLD = KIT / "scaffold"
TEXT_SUFFIXES = {".md", ".json", ".godot", ".gd", ".cmd", ".py", ".tscn", ".txt", ".svg", ""}
SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
NO_WINDOW = 0x08000000 if sys.platform == "win32" else 0


def fail(message):
    print(json.dumps({"ok": False, "message": message}, indent=2))
    sys.exit(1)


def git(args, cwd, env=None):
    r = subprocess.run(["git"] + args, cwd=str(cwd), capture_output=True, text=True,
                       encoding="utf-8", errors="replace", creationflags=NO_WINDOW, env=env)
    if r.returncode != 0:
        fail(f"git {' '.join(args)} failed: {(r.stderr or r.stdout).strip()}")
    return r.stdout.strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("slug")
    ap.add_argument("--name", required=True)
    ap.add_argument("--description", default="")
    ap.add_argument("--dest", default="")
    ap.add_argument("--pitch", default="")
    ap.add_argument("--no-godot-check", action="store_true")
    a = ap.parse_args()
    try:
        kit = kit_config.load()
    except ValueError as e:
        fail(str(e))

    if not SLUG_RE.match(a.slug):
        fail("The slug is lowercase words joined by hyphens, e.g. lantern-shift.")
    name = a.name.strip()
    if not name or any(c in name for c in '"{}\\'):
        fail("The name must not be empty or contain quotes, braces or backslashes.")
    repo_dir = "".join(w[:1].upper() + w[1:] for w in re.findall(r"[A-Za-z0-9]+", name))
    if not repo_dir:
        fail("The name has no letters or digits to make a folder name from.")
    dest_root = Path(a.dest).resolve() if a.dest else kit["projects_dir"]
    repo = dest_root / repo_dir
    worktrees = dest_root / f"{repo_dir}-worktrees"
    if repo.exists():
        fail(f"{repo} already exists. Nothing was changed.")
    if worktrees.exists() and any(worktrees.iterdir()):
        fail(f"{worktrees} already exists and is not empty. Nothing was changed.")
    pitch = Path(a.pitch).resolve() if a.pitch else None
    if pitch and not pitch.is_file():
        fail(f"No pitch file at {pitch}.")

    description = a.description.strip().replace('"', "'") or f"{name}: a new game. See design/pitch.md."
    fills = {"{{GAME_NAME}}": name, "{{GAME_SLUG}}": a.slug, "{{REPO_DIR}}": repo_dir,
             "{{GAME_DESCRIPTION}}": description, "{{HARNESS}}": kit["harness"]}

    shutil.copytree(SCAFFOLD, repo, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".godot"))
    for f in repo.rglob("*"):
        if not f.is_file() or f.suffix.lower() not in TEXT_SUFFIXES:
            continue
        try:
            raw = f.read_bytes()
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            continue
        new = text
        for k, v in fills.items():
            new = new.replace(k, v)
        if new != text:
            f.write_bytes(new.encode("utf-8"))  # bytes, so line endings stay as they were
    for d in ("new", "inprogress", "failed", "backlog"):
        (repo / "tasks" / d).mkdir(parents=True, exist_ok=True)
        (repo / "tasks" / d / ".gitkeep").touch()
    if pitch:
        shutil.copy(str(pitch), repo / "design" / "pitch.md")
    else:
        (repo / "design" / "pitch.md").write_text(
            f"# {name}\n\n(The pitch goes here. The studio Design Partner writes it with the designer.)\n",
            encoding="utf-8")

    env = dict(os.environ, STUDIO_TASK="1")
    git(["init", "-b", "main"], repo)
    git(["config", "core.hooksPath", "tools/studio/hooks"], repo)
    git(["config", "studio.base", "main"], repo)
    git(["config", "core.autocrlf", "false"], repo)
    git(["add", "-A"], repo)
    # Hooks must be executable for Git to run them on any platform.
    git(["update-index", "--chmod=+x", "tools/studio/hooks/pre-commit",
         "tools/studio/hooks/reference-transaction"], repo)
    git(["commit", "-m", f"Scaffold {name} from StudioKit"], repo, env=env)
    sha = git(["rev-parse", "--short", "HEAD"], repo)

    godot = "skipped"
    if not a.no_godot_check:
        # Prove the scaffold is a working Godot project, in a throwaway worktree:
        # Godot never runs in the main checkout.
        check = worktrees / "_scaffold_check"
        worktrees.mkdir(parents=True, exist_ok=True)
        git(["worktree", "add", "--detach", str(check), "main"], repo)
        try:
            r = subprocess.run(".\\run.cmd test", shell=True, cwd=str(check), capture_output=True,
                               text=True, encoding="utf-8", errors="replace", timeout=900,
                               creationflags=NO_WINDOW)
            godot = "tests passed" if r.returncode == 0 else (
                "TESTS FAILED: " + ((r.stdout or "") + (r.stderr or ""))[-600:])
            if r.returncode == 0:
                # The first import writes .uid and .import files beside the sources.
                # Commit them now, so no later worktree starts with untracked files.
                made = git(["ls-files", "--others", "--exclude-standard"], check).splitlines()
                for rel in made:
                    (repo / rel).parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy(str(check / rel), repo / rel)
                if made:
                    git(["add", "--"] + made, repo)
                    git(["commit", "-m", "Godot import metadata"], repo, env=env)
                    sha = git(["rev-parse", "--short", "HEAD"], repo)
        except Exception as e:
            godot = f"could not run the tests: {e}"
        finally:
            git(["worktree", "remove", "--force", str(check)], repo)

    print(json.dumps({
        "ok": godot in ("skipped", "tests passed"),
        "game": name, "slug": a.slug, "repo": str(repo), "worktrees": str(worktrees),
        "head_commit": sha, "godot_check": godot,
        "gate": str(repo / "tools" / "studio" / "studio_task.py"),
        "shared_folder": str(kit["shared_dir"] / a.slug), "harness": kit["harness"],
        "next": "Ask the designer to approve a private GitHub remote "
                f"(gh repo create {repo_dir} --private --source \"{repo}\" --remote origin), "
                f"then `git -C \"{repo}\" push -u origin main`. After that, create the team.",
    }, indent=2))


if __name__ == "__main__":
    main()
