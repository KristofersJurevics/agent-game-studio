---
name: designer-answers-processing
description: "Handles designer answers to question sets: runs studio_task.py
  answers, checks the channel for existing posts, queues follow-up briefs, and
  reports open sets. Use when the designer answers a question set from the
  inbox."
---

## Procedure

1. Run `py -3 tools/studio/studio_task.py answers` from the project root. Read everything it prints before acting; it lists each answered set and what follows from it.
2. Before posting anything, read the game channel history and look for an existing post that covers each answer set. If one exists, do not post again for that set. Treat a post as covering a set only if it names the set's answers.
3. Group sets that arrived together. Write one combined channel message for the group, not one per set.
4. For each answer that differs from what was built, queue exactly one follow-up task with `py -3 tools/studio/studio_task.py queue <brief path>`. Answers that match the build need no task. Queue only after the brief is written and its ids and dependencies are checked. If an answer conflicts with another of the designer's own answers or decisions (one a queued brief carries out included), do not choose: file one question set asking which stands, and queue nothing for it. A call made on the designer's behalf (marked as decided under their delegation) is not theirs: their answer overrules it. Brief the answer and make it win over any queued brief that carries out that call (`depends_on` that brief, or say it wins). When only part of an answer set is open, brief the settled part now (tunables as flagged placeholders) and ask only about the open part.
5. If an answer changes creative direction (art, music, sound, boss behaviour), send it to the Design Partner first. Brief Art and Audio on logistics only after the direction is recorded. Queue the Coder swap-in task after the assets exist.
6. Check a brief's `depends_on` value against the task template before queuing. Use the plain numeric id form that the queue accepts.
7. Close with a channel message that states: which answers came in, which tasks were queued and why, and which question sets are still open.
8. List the open question sets by id. Tell the designer they can answer on the inbox page or say "ask me the open questions".

## Pitfalls

- Check the channel before posting, because a repeated post confuses the team about which answers were handled; one combined post per group avoids that.
- Do not queue a second brief for an answer already covered by a queued brief, because duplicate tasks build the same change twice.
- Read a queued brief in full before judging it, because a header and decision paragraph can hide requirements that conflict with a new answer.
- Do not use an unrecorded file reference or a guessed id, because the queue rejects it and the swap then targets the wrong file.
- Keep the designer's answer exact in the record, because a paraphrase can change the decision it was meant to record.
- Do not run or test the game as part of an answers run, because the run only records answers and queues work; say that a task is not yet built or tested.
- A tool call that fails on input validation has not done its work; read the error, correct the field named in it, and retry once.

## Output checks

- Every answer set printed by `answers` is either covered by a channel post, or named as already covered.
- Each queued task maps to one differing answer, and its brief names the answer it implements.
- The channel message names the answers received, the tasks queued, and the open sets.
- Nothing is reported as built, tested or heard unless a tool confirmed it.
- No roadmap or plan file is changed unless the run explicitly asks for it.
