"""python test_turn.py  -> real processes and real locks.

Jobs hold their turn until the test opens a gate file, so the result does not
depend on how fast the machine is. LIMIT is only a deadline for a hung test.
"""
import argparse, contextlib, importlib.util, io, os, subprocess, sys, tempfile, threading, time, unittest
from pathlib import Path
from unittest import mock

TURN = str(Path(__file__).with_name("turn.py"))
LIMIT = 300
JOB = """
import sys, time, pathlib
folder, name = pathlib.Path(sys.argv[1]), sys.argv[2]
def log(mark):
    with open(folder / "log", "a", encoding="utf-8") as f: f.write(mark + name + " ")
log("+")
while not (folder / ("open-" + name)).exists():
    if (folder / "over").exists() or not folder.exists(): sys.exit(1)  # test ended: leave no orphan
    time.sleep(0.05)
log("-")
"""


class Turns(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.dir = Path(self.tmp.name)
        self.env = {k: v for k, v in os.environ.items() if k != "HEAVY_TURN_HELD"}
        self.env["HEAVY_TURNS_DIR"] = str(self.dir / "line")
        self.jobs = []

    def tearDown(self):
        (self.dir / "over").touch()
        for j in self.jobs:
            if j.poll() is None:
                j.kill()
            j.wait()
        self.tmp.cleanup()

    def start(self, name, *opts):
        j = subprocess.Popen([sys.executable, TURN, "run", "--name", name, "--poll", "0.1", *opts, "--",
                              sys.executable, "-c", JOB, str(self.dir), name], env=self.env, stderr=subprocess.DEVNULL)
        self.jobs.append(j)
        return j

    def open(self, *names):
        for n in names:
            (self.dir / f"open-{n}").touch()

    def log(self):
        f = self.dir / "log"
        return f.read_text(encoding="utf-8").split() if f.exists() else []

    def status(self):
        return subprocess.run([sys.executable, TURN, "status"], env=self.env, capture_output=True, text=True).stdout

    def until(self, what):
        end = time.time() + LIMIT
        while time.time() < end:
            if what():
                return
            time.sleep(0.1)
        self.fail(f"deadline; log {self.log()}; status {self.status()}")

    def in_line(self, name):
        self.until(lambda: f" {name}  (pid" in self.status())

    def test_one_at_a_time_in_order_of_arrival(self):
        jobs = []
        for n in "abc":
            jobs.append(self.start(n))
            self.in_line(n)
        self.until(lambda: self.log() == ["+a"])
        self.open("c", "b")  # ready first, but they arrived later
        self.assertEqual(self.log(), ["+a"])
        self.open("a")
        self.assertEqual([j.wait(LIMIT) for j in jobs], [0, 0, 0])
        self.assertEqual(self.log(), ["+a", "-a", "+b", "-b", "+c", "-c"])
        self.assertIn("free", self.status())

    def test_simultaneous_arrivals_never_overlap(self):
        names = "012345"
        self.open(*names)
        jobs = [self.start(n) for n in names]
        self.assertEqual([j.wait(LIMIT) for j in jobs], [0] * 6)
        seen = self.log()
        self.assertEqual(len(seen), 12)
        for opened, closed in zip(seen[::2], seen[1::2]):
            self.assertEqual((opened[0], closed), ("+", "-" + opened[1:]))

    def test_a_crowd_never_exceeds_the_slots(self):
        # Threads in one process: every ticket still takes its own real OS lock,
        # and no program has to start, so this is a fair check on a busy machine.
        spec = importlib.util.spec_from_file_location("turn_module", TURN)
        turn = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(turn)
        turn.HOME = self.dir / "crowd"
        for slots in (1, 3):
            guard, inside, most, done = threading.Lock(), [0], [0], []

            def job(command, low):
                with guard:
                    inside[0] += 1
                    most[0] = max(most[0], inside[0])
                time.sleep(0.02)
                with guard:
                    inside[0] -= 1
                    done.append(command[0])
                return 0

            turn.run_command = job
            codes = []

            def go(n):
                codes.append(turn.run(argparse.Namespace(name=str(n), slots=slots, max_wait=LIMIT, poll=0.02,
                                                         low=False, command=[n])))

            with mock.patch.dict(os.environ), contextlib.redirect_stderr(io.StringIO()):
                os.environ.pop("HEAVY_TURN_HELD", None)
                crowd = [threading.Thread(target=go, args=(n,), daemon=True) for n in range(24)]
                for c in crowd:
                    c.start()
                for c in crowd:
                    c.join(LIMIT)
            self.assertEqual(codes, [0] * 24)
            self.assertEqual(sorted(done), list(range(24)))
            self.assertLessEqual(most[0], slots)
            self.assertEqual(list(turn.HOME.glob("*.ticket")), [])

    def test_two_slots_and_no_third(self):
        jobs = [self.start("a", "--slots", "2"), self.start("b", "--slots", "2")]
        self.until(lambda: sorted(self.log()) == ["+a", "+b"])
        jobs.append(self.start("c", "--slots", "2"))
        self.in_line("c")
        self.assertNotIn("+c", self.log())
        self.open("a", "b", "c")
        self.assertEqual([j.wait(LIMIT) for j in jobs], [0, 0, 0])

    def test_killed_job_frees_its_place(self):
        a = self.start("a")
        self.until(lambda: "+a" in self.log())
        b = self.start("b")
        self.in_line("b")
        a.kill()
        self.open("a", "b")
        self.assertEqual(b.wait(LIMIT), 0)
        self.assertIn("-b", self.log())

    def test_gives_up_without_running(self):
        self.start("a")
        self.until(lambda: "+a" in self.log())
        b = self.start("b", "--max-wait", "0.5")
        self.assertEqual(b.wait(LIMIT), 75)
        self.assertNotIn("+b", self.log())
        self.open("a")

    def test_exit_code_and_nested_turn(self):
        inner = [sys.executable, TURN, "run", "--name", "in", "--", sys.executable, "-c", "raise SystemExit(7)"]
        r = subprocess.run([sys.executable, TURN, "run", "--name", "out", "--", *inner], env=self.env, timeout=LIMIT)
        self.assertEqual(r.returncode, 7)

    def test_missing_command_is_reported(self):
        r = subprocess.run([sys.executable, TURN, "run", "--name", "x", "--", "no-such-program-xyz"],
                           env=self.env, timeout=LIMIT, capture_output=True)
        self.assertEqual(r.returncode, 127)
        self.assertIn("free", self.status())

    def test_name_outside_the_console_encoding(self):
        env = dict(self.env, PYTHONIOENCODING="cp1252")
        self.start("\U0001F3AC film")
        self.in_line("film")
        r = subprocess.run([sys.executable, TURN, "status"], env=env, capture_output=True, timeout=LIMIT)
        self.assertEqual(r.returncode, 0)
        self.assertIn(b"film", r.stdout)

    @unittest.skipUnless(os.name == "nt", "cmd.exe only")
    def test_batch_file_arguments_cannot_run_a_second_command(self):
        bat = self.dir / "tool.cmd"
        bat.write_text("@echo ran> \"%~dp0ran.txt\"\n")
        for arg in ("a|b", "a&b", "%PATH%"):
            r = subprocess.run([sys.executable, TURN, "run", "--name", "x", "--", str(bat), arg],
                               env=self.env, capture_output=True, timeout=LIMIT)
            self.assertEqual(r.returncode, 2)
        self.assertFalse((self.dir / "ran.txt").exists())

    def test_leftover_ticket_does_not_block_or_collide(self):
        line = self.dir / "line"
        line.mkdir()
        left = line / "000000007.ticket"
        left.write_text("{}")
        with open(left):  # an antivirus or another reader has it open
            self.open("a")
            self.assertEqual(self.start("a").wait(LIMIT), 0)
        self.assertIn("free", self.status())
        self.assertFalse(left.exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
