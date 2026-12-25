---
name: commit
description: Commit finished work in this repository. Use at the end of every task that changed files here, without waiting to be asked - Sultan wants every finished piece of work committed.
---

# Commit finished work

Sultan asked for this on 2026-12-26: always commit, do not ask first.

1. Run `git status --short`. Commit only the files you changed yourself. Other
   agents (Codex, other Claude threads) may be editing this same folder: leave
   their changes alone, and stage by path, never with `git add -A`.
2. If a file holds both your edits and someone else's, stage only your part.
3. Run the smoke scenes that cover the change (`tools/*Smoke.tscn`, headless).
   If one fails, fix it, or say in the commit message and the reply that it fails.
4. Commit one topic at a time. The message says in plain English what changed
   for the game.
5. Tell Sultan in one line, in Russian, what was committed and where.

Committing is always allowed. Never force-push, and never commit secrets,
`.godot/`, temporary files or reference pictures.
