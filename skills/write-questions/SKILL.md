---
name: write-questions
description: How any studio agent puts a decision to the designer as a questions
  file, instead of asking in chat or deciding itself. Use whenever work turns up
  a choice that changes how the game plays, looks, sounds or reads, an approval
  that is needed, or an "A or B?" that only the designer can answer.
---

# Put a decision to the designer

The designer answers questions as cards, in one place per game. Your job is
to make each card answerable in under a minute, by someone who has not read
your work.

## When

- A choice that changes how the game plays, looks, sounds or reads.
- An approval you need before spending shared quota or doing a large batch.
- "Does this feel right?" where only a person can judge.

Not for things you can find out yourself by reading the code, the pitch or a
`DECISIONS.md`. Look first.

## Before you file

1. Search the designer's inbox and the task folders (`tasks/completed/` and the
   current task's folder) for a question set on the same decision.
2. If one exists and is unanswered, wait for it, or add your point to it. Do not
   file a second set. Duplicate sets make others re-ask, and can conflict with
   an answer already given.
3. If one exists and is answered, use that answer. Do not re-ask it.
4. If you have a new point on a decision that is already filed, add it to the
   existing set with a new question id.

One decision goes in one set.

## The file

One JSON object:

    {
      "title": "short name for this set of decisions",
      "summary": "one or two sentences of context",
      "from": "your role, e.g. Playtester",
      "links": ["design/combat/DECISIONS.md"],
      "questions": [
        {
          "id": "q1",
          "question": "One decision, phrased as a question?",
          "context": "What it affects and the trade-off, in 1-3 plain sentences. Say how to see it in the game when that helps.",
          "options": [
            {"label": "Short choice", "detail": "What choosing it means."},
            {"label": "Other choice", "detail": "What choosing it means."}
          ],
          "recommended": 0,
          "multi": false,
          "media": ["captures/menu_a.png"]
        }
      ]
    }

Rules:

- One decision per question. If the answer to one changes another, say so in
  the context of the second.
- 2 to 4 options, each a real choice you could act on. No "Other": the
  designer can always add a note.
- `recommended` is the index of the option you would pick, or `null` if you
  have no basis. Say why in the context. A recommendation is not a decision.
- `multi` is true only when several options can be picked together.
- `media`: up to 6 repo paths (images or audio) the designer needs to see or
  hear to answer. Capture them first.
- At most 12 questions. If you have more, most are not the designer's to make.
- Write for someone arriving cold: no task numbers without a few words on
  what they were, no internal names without explaining them.

## Where it goes

**During a coding task (Coder):** save it as `TASK_QUESTIONS.json` at the
worktree root, and keep the questions in `TASK_REPORT.md` too. The gate
archives it when the task merges. Then build what the brief asks for, or the
smallest reversible version where the brief is silent.

**Anyone else:** save it in your workspace, then file it:

    py -3 "<repo>\tools\studio\studio_task.py" ask <slug> <path>

with a slug that says where it came from, such as `playtest-2026-11-20` or
`art-title-screen`. The gate checks the file and commits it to
`tasks/completed/<slug>/questions.json`.

## Then

Carry on with work that does not depend on the answer. Say in your reply that
questions are waiting and how many. Do not ask again in chat, and do not act
on your own recommendation. If the same decision is already waiting in another
set, say so and point to it instead of filing again.
