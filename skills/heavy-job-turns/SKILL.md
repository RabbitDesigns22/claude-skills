---
name: heavy-job-turns
description: >-
  Load before starting a heavy job (video render, full test suite, build, npm ci, load test, batch image or audio processing, scan of gigabytes of files) on a computer where other agents, chats or sessions may be working at the same time, and when an orchestrator hands heavy work to several sessions at once. It makes the jobs take turns through a small script with a real first-come line that cleans up after crashes, so the machine stops running at 100% with everything slow. Use it too when timeouts, flaky tests or bad load-test numbers may only mean the machine was busy. Triggers on "one render at a time", "wait your turn", "the computer is slow", "CPU at 100%", "everything times out", "render queue", "un render a la vez", "turno de render", "la laptop está lenta", "se traba la compu", "está al 100%". Not for cloud job queues or CI runners, and not for database or file-edit locks between agents.
license: MIT
---

# Heavy job turns

"One render at a time, wait your turn" is an order nobody can follow if no one can see whose turn it is. Each agent looks, sees nothing in its own window, and starts. Ten sessions later the machine is at 100%, every job takes many times longer, and healthy tests fail by timeout. Then agents "fix" it by raising timeouts or retrying, which adds more load.

This skill gives every session on the computer the same line.

## Run a heavy job

```bash
python <skill folder>/scripts/turn.py run --name "render: client A, video 1" -- npx remotion render Video1 out/v1.mp4
```

It waits in line, runs the command when its turn comes, and returns the command's own exit code. `python <skill folder>/scripts/turn.py status` shows what is running and who is waiting.

- **Start it in the background** when your tool has a time limit (in Claude Code, `run_in_background`). Time in line counts against the limit, and a foreground call cut at 2 or 10 minutes loses its place.
- **While you wait, do light work**: write, read, edit, prepare the next piece. Do not poll `status` in a loop; the completion notice tells you.
- **Name it so another session understands it**: what, for whom. No secrets or private client data in the name.
- **Exit code 75** means it gave up waiting and ran nothing. Look at `status` and report who is ahead. Do not run the command outside the line.
- For several commands, put them in one script and take one turn. Do not hold a turn while you think, or wait for a person.

## What takes a turn

| Takes a turn | Goes straight ahead |
|---|---|
| Video renders and encodes | Editing files, git, reading logs |
| Full test suites, type checks of a whole project | One test file while you code |
| Builds, `npm ci`, installs that compile | Starting a dev server |
| Load and performance tests | One HTTP request, one API read |
| Batch image, audio or transcription jobs | One image, one still frame |
| Scans over gigabytes of files | A search inside one project |

Rule of thumb: if it uses most of the CPU for more than about a minute, it takes a turn. Never put a server or watcher in the line: it does not end, so nobody else gets a turn.

## Slots

The default is one heavy job at a time. Use `--slots 2` only if the machine still has free CPU and memory with one job running, and only if **every** session uses the same number: each job checks its own limit. Write the number once, in the project rules or the order.

## When the machine is already busy

1. Look before you blame the code. Check CPU and free memory. At 90% or more, a timeout or a slow test says nothing about your change.
2. **Do not raise timeouts, retry, or start a second copy.** Take a turn and run it again.
3. Throw away speed numbers (load tests, frames per second, response times) measured on a busy machine. Measure again inside a turn.
4. Do not lower the priority of a job to "be nice" while the CPU is full: it hardly advances and holds everyone's turn meanwhile. Use `--low` only when the machine has room and you just want the desktop to stay responsive.
5. Never kill another session's process to make room. Tell its session, the orchestrator or the user.

## If you hand out the work

Put the exact command in the order, not just "one at a time":

> Heavy jobs go through `python <full path>/scripts/turn.py run --name "<what>: <client>" -- <command>`, in the background. Do the light work while you wait.

Start sessions in the order you want them served: the line is first come, first served, with no priorities.

## Limits

- It only coordinates sessions that use it. Jobs started without it are invisible to the line, so check real CPU use too.
- One computer and one user account. WSL and containers have their own home folder, so they get a separate line unless `HEAVY_TURNS_DIR` points to a shared one.
- If only `turn.py` is killed, the command it started may keep running while its place is already free. Stop the whole job, not just the wrapper.
- On Windows, `npx`, `npm` and other `.cmd` tools refuse arguments with `& | < > ^ % !` or quotes, because the Windows shell would run them as something else. Put that command in a script and run the script.
- Python 3.8+ (on many macOS and Linux systems it is called `python3`), standard library only. It writes small ticket files in `~/.heavy-job-turns` and uses no network. It runs the command you give it, with your permissions, so the usual rules for approving that command still apply.
