# Contributing to StudioKit

Use Windows with Python 3.11 or newer and Git. From the repository root, run
both dry runs before opening a pull request:

```bat
py -3 tests\test_gate.py
py -3 tests\test_ask_model.py
```

Both runs must pass. They use throwaway repositories and fake model replies,
so you can run them without a model key or a Godot project.

The gate enforces its rules in code. If a change loosens a rule, explain why
in the pull request and add a test for the intended behavior.

Keep keys, usernames, and machine-specific paths out of tracked files. Put
machine settings in the gitignored `kit.local.json`. Start with
[`kit.local.example.json`](kit.local.example.json) and use placeholders in
examples, logs, and issue reports.

Write short, plain sentences in the role files. Give the reason for a rule
when it is not obvious.
