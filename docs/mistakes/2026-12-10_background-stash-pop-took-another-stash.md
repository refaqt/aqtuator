# 2026-12-10 — A background stash pop took someone else's stash

## What happened

To compare `doqs.sh check` with and without a change, the agent ran one command:
`git stash`, then the check, then `git stash pop`. The check took longer than two minutes, so the
tool moved the command to the background. The agent thought the command had stopped, and ran
`git stash pop` itself. Its own change came back.

Later the background command finished and ran its own `git stash pop`. The newest stash was now a
GitHub Desktop stash of Niels Bosmans for the branch `dev-end-stops-and-switches`. Git applied it
to the agent's branch. Six `.FCStd` files got conflicts. Because of the conflicts, git kept the
stash, so nothing was lost. The agent put the six files back to the branch state.

## Why it went wrong

- `git stash pop` takes the newest stash, whoever made it. GitHub Desktop keeps its own stashes in
  the same list.
- A command that goes to the background keeps running. Its later steps still run, after the
  agent has changed the state they expect.

## Prevention rule

Never use `git stash` in a command that can run long or in the background. To compare a check with
and without a change, run the check in a separate worktree (`git worktree add`) or on a clean
checkout of `origin/main`. If you must stash, name the stash (`git stash push -m <name>`) and apply
it by that name, never with a bare `git stash pop`.

## Related

- [Roller bearings for the thicker seal strip](../log/2026-12-10_roller-bearings-for-the-thicker-strip.md),
  the task during which this happened.
