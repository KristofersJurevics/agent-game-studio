# {{GAME_NAME}}

{{GAME_DESCRIPTION}}

Godot 4.7, GDScript. Built by a team of agents; the designer makes every design
call. This file is the single source of rules for the game. Agents read it at
the start of every run.

- Pitch and design documents: `design/` (start with `design/pitch.md`).
- Roadmap: `tasks/ROADMAP.md`.
- Completed task history: `tasks/completed/INDEX.md`. These are historical
  records; verify details against the current code.

## Commands

Call the launcher with a path: `./run.cmd test` (Bash) or `.\run.cmd test`
(PowerShell).

    run.cmd                      play
    run.cmd editor               Godot editor
    run.cmd import               headless import (after adding assets or class_name scripts)
    run.cmd test [Name ...]      every tests/*Test.tscn, headless. Must pass before you finish.
    run.cmd shot <scene> <out.png> [frames] [--key value ...]
                                 render a scene in a real window and save a PNG; then
                                 Read the PNG to see it. Use this for anything visual.
    run.cmd playtest [args]      headless playtest harness, once it is built
                                 (docs/playtest_hooks.md).

Godot 4.7 is found through the `GODOT_DIR` environment variable (the folder
holding the two Godot executables; `..._console.exe` is the one for headless
output). `run.cmd` says so if it is not set.

## How work reaches the main branch

`main` only changes through `tools/studio/studio_task.py`. A git hook refuses
anything else.

- **Never run Godot in the main checkout.** An interrupted import there has
  corrupted `.import` and `.tres` files and left empty font `.tmp` files in
  the past. Godot runs only in a task worktree, the `_playtest` worktree or
  the `_proto` worktree.
- **Coding happens in a task worktree** that `studio_task.py start` creates.
  Do not run `git commit`, `git merge`, `git push`, `git reset --hard`,
  `git clean` or `git checkout -- <path>` yourself. `studio_task.py submit`
  commits; the merge happens after QA approves.
- **A task may not change `tasks/` or `tools/studio/`.** `submit` refuses.
- Before `submit`, write `TASK_REPORT.md` at the worktree root with these sections:
  - `## Summary`: one or two plain sentences saying what now exists or works
    (they become the commit message and the designer's notification), then detail
  - `## Changes`: files added or modified, and why
  - `## Designer checks`: things only a human can judge, as exact steps; "None" if none
  - `## Issues`: problems hit, workarounds, anything needing attention
  - `## Follow-ups`: suggested next tasks, if any

## The designer decides

Make no design call. If a task leaves a decision that changes how the game
plays, looks, sounds or reads, write the options and your recommendation to
`TASK_QUESTIONS.json` at the worktree root (and keep them in the report), then
build the version the brief asks for, or the smallest reversible one if the
brief is silent. Never ask in chat.

`TASK_QUESTIONS.json` is one JSON object:

    "title"     short name for this set of decisions
    "summary"   one or two sentences of context
    "links"     repo paths worth opening first; may be []
    "questions" a list, at most 12, each with:
        "id"          short and unique, e.g. "q1"
        "question"    one decision, phrased as a question
        "context"     what it affects and the trade-off, in 1-3 plain sentences
        "options"     2-4 objects {"label": short choice, "detail": what choosing it means}
        "recommended" index of your recommended option, or null
        "multi"       true only when several options can be picked together
        "media"       optional: up to 6 repo paths of images or audio to judge by

The designer can always add a free-text note, so don't add an "Other" option.

## Rules

1. **GDScript only.** No C#, no GDExtension without the designer's approval.
2. **Rules run headless and are deterministic.** Game logic lives in plain
   `RefCounted` classes under `scripts/core/` (and siblings) with no scene or
   node dependencies, so it runs in tests and in the playtest harness. Nodes
   only present it. All randomness comes from `SeededRng`
   (`scripts/core/seeded_rng.gd`), never global `randf()`, `randi()` or
   `Array.shuffle()`. Same seed and same decisions give the same run.
3. **Every player decision goes through one place.** When the game asks the
   player to choose something, the rules expose it as a decision a policy
   object can answer (docs/playtest_hooks.md). This is what lets a bot and an
   AI play the game. Do not bury a player choice inside UI code.
4. **Content is data.** Cards, levels, enemies, items and the like are data
   files under `data/`, readable by the designer, not constants in code.
5. **Input goes through named Input Map actions**, never raw keycodes in
   gameplay code. Debug keys are the exception.
6. **Tunables** go in one config script with a label, range, default and help
   text, so the designer can change them without reading code.
7. **Asset log.** Every asset added goes in `assets/CREDITS.md`: source,
   licence, and for generated art the tool, model and prompt.
8. **Feel and look are the designer's call.** Expose knobs, capture
   screenshots with `run.cmd shot`, and list what to try under
   `## Designer checks`.

## Code conventions

- Static typing everywhere (`var speed: float`, `-> void`). Tabs for indentation.
- Files `snake_case.gd`; scenes `PascalCase.tscn`; `class_name` in PascalCase.
  Avoid names that collide with Godot classes.
- Doc comments (`##`) on classes and non-obvious functions. Explain why.
- Prefer small scenes built in code or minimal `.tscn` files.

## Tests

- A test is a scene `tests/<Name>Test.tscn` whose script calls
  `TestUtil.begin(get_tree(), "Name test", <min_checks>)`, then
  `TestUtil.check(...)`, then `TestUtil.finish(get_tree())`. New scenes are
  discovered automatically.
- `tools/test_runner.py` fails a scene that exits non-zero, times out, or
  prints `SCRIPT ERROR`. Set `min_checks` to the number of checks the suite
  runs so a runtime error that skips checks is caught.
- Never weaken a test to make it pass. If a test is wrong, fix it and say so
  in the report.

## Gotchas

- New `class_name` scripts need `run.cmd import` before headless runs see them
  (`run.cmd test` imports first).
- Git Bash `sed -i` strips CRLF line endings and heredocs mangle backslashes.
  For multi-line edits use the editor tools or a Python script.
- Rendering does not happen under `--headless`; use `run.cmd shot` to see things.
- PowerShell 5.1 drops empty `""` arguments to native commands; pass real values.
- Never end a run while a background process you started is still going.
  Wait for it or kill it.

Add a gotcha here when a task learns one the hard way. This section is how
the next run avoids it.
