#!/usr/bin/env python3
"""Take turns on heavy jobs when many agents share one computer.

  python turn.py run --name "render: client A" -- npx remotion render ...
  python turn.py status

run     waits in line (first come, first served), runs the command when its
        turn comes, and returns the command's own exit code.
status  shows what is running and who is waiting.

Options for run:
  --slots N      heavy jobs allowed at once (default 1; everyone must use the same N)
  --max-wait S   give up after S seconds in line, exit code 75 (default 3600)
  --low          run below normal CPU priority, to keep the desktop responsive

The line lives in ~/.heavy-job-turns (or HEAVY_TURNS_DIR). Each job holds an
operating-system lock on its ticket, so a job that crashes or is killed gives
up its place by itself: there are no stale locks to clean. Local files only,
no network.
"""
import argparse, json, os, shutil, subprocess, sys, time
from pathlib import Path

HOME = Path(os.environ.get("HEAVY_TURNS_DIR") or Path.home() / ".heavy-job-turns")
FAR = 1 << 20  # lock a byte past the text, so the ticket stays readable on Windows
GAVE_UP = 75

if os.name == "nt":
    import msvcrt

    def try_lock(fd):
        os.lseek(fd, FAR, os.SEEK_SET)
        try:
            msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
            return True
        except PermissionError:
            return False
else:
    import fcntl

    def try_lock(fd):
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return True
        except BlockingIOError:
            return False


class Mutex:
    """Short lock around every read or change of the line."""

    def __enter__(self):
        HOME.mkdir(parents=True, exist_ok=True)
        self.fd = os.open(HOME / "mutex", os.O_RDWR | os.O_CREAT)
        while not try_lock(self.fd):
            time.sleep(0.05)

    def __exit__(self, *_):
        os.close(self.fd)  # closing releases the lock


def remove(path):
    # Windows refuses while someone else has the file open. Leaving it is safe:
    # nobody holds its lock, so the next look at the line removes it.
    try:
        path.unlink()
    except (FileNotFoundError, PermissionError):
        pass


def line(own=None):
    """Live tickets in order. Call inside Mutex. Removes tickets of dead jobs."""
    live = []
    for path in sorted(HOME.glob("*.ticket")):
        if path != own:
            fd = os.open(path, os.O_RDWR)
            dead = try_lock(fd)
            os.close(fd)
            if dead:
                remove(path)
                continue
        live.append(path)
    return live


def info(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def write(fd, data):
    os.lseek(fd, 0, os.SEEK_SET)
    os.ftruncate(fd, 0)
    os.write(fd, json.dumps(data).encode())


def describe(path):
    d = info(path)
    minutes = (time.time() - d.get("since", time.time())) / 60
    return f"{d.get('state', '?'):8} {minutes:5.1f} min  {d.get('name', '?')}  (pid {d.get('pid', '?')})"


def run_command(command, low):
    # npx, npm and friends are .cmd files on Windows and need their full path.
    command = [shutil.which(command[0]) or command[0], *command[1:]]
    if os.name == "nt" and command[0].lower().endswith((".cmd", ".bat")):
        # cmd.exe would read these as pipes, redirections or a second command.
        if any(set('&|<>^%"!') & set(arg) for arg in command[1:]):
            print("[turn] on Windows this command cannot safely take & | < > ^ % ! or quotes in its "
                  "arguments; put it in a script and run the script. Nothing was run.", file=sys.stderr)
            return 2
    env = dict(os.environ, HEAVY_TURN_HELD="1")
    kwargs = {}
    if low:
        if os.name == "nt":
            kwargs["creationflags"] = subprocess.BELOW_NORMAL_PRIORITY_CLASS
        else:
            command = ["nice", "-n", "5", *command]
    try:
        code = subprocess.call(command, env=env, **kwargs)
        return 128 - code if os.name != "nt" and code < 0 else code  # killed by a signal: 137, 143...
    except OSError as e:
        print(f"[turn] could not start: {e}", file=sys.stderr)
        return 127


def run(a):
    if os.environ.get("HEAVY_TURN_HELD"):
        return run_command(a.command, a.low)  # already inside a turn: never wait for ourselves
    me = dict(name=a.name, pid=os.getpid(), state="waiting", since=time.time())
    with Mutex():
        line()  # clear dead tickets first
        last = max((int(p.stem) for p in HOME.glob("*.ticket")), default=0)
        ticket = HOME / f"{last + 1:09d}.ticket"
        fd = os.open(ticket, os.O_RDWR | os.O_CREAT | os.O_EXCL)
        try_lock(fd)
        write(fd, me)
    told = None
    try:
        while True:
            with Mutex():
                ahead = line(own=ticket)
                ahead = ahead[:ahead.index(ticket)]
                if len(ahead) < a.slots:
                    me.update(state="running", since=time.time())
                    write(fd, me)
                    break
                next_up = describe(ahead[0])
            if len(ahead) != told:
                told = len(ahead)
                print(f"[turn] {a.name}: {told} ahead. Next: {next_up}", file=sys.stderr, flush=True)
            if time.time() - me["since"] > a.max_wait:
                print(f"[turn] {a.name}: gave up after {a.max_wait} s in line; nothing was run", file=sys.stderr)
                return GAVE_UP
            time.sleep(a.poll)
        print(f"[turn] {a.name}: running", file=sys.stderr, flush=True)
        return run_command(a.command, a.low)
    finally:
        with Mutex():
            os.close(fd)
            remove(ticket)


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(errors="replace")  # a job name may not fit the console's encoding
    argv, command = sys.argv[1:], []
    if "--" in argv:
        cut = argv.index("--")
        argv, command = argv[:cut], argv[cut + 1:]
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="action", required=True)
    r = sub.add_parser("run")
    r.add_argument("--name", required=True)
    r.add_argument("--slots", type=int, default=1)
    r.add_argument("--max-wait", type=float, default=3600)
    r.add_argument("--poll", type=float, default=2, help=argparse.SUPPRESS)
    r.add_argument("--low", action="store_true")
    sub.add_parser("status")
    a = p.parse_args(argv)
    if a.action == "status":
        with Mutex():
            rows = [describe(t) for t in line()]
        print("\n".join(rows) or "free: nothing running, nobody waiting")
        return 0
    if not command:
        p.error("put the command after --")
    if a.slots < 1:
        p.error("--slots must be 1 or more")
    a.command = command
    return run(a)


if __name__ == "__main__":
    sys.exit(main())
