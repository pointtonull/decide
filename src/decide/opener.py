"""`decide-open`: run a screen in a split pane next to the session and say how it went (ADR 0011, after ADR 0005).

    decide-open [--split CMD] [--away-after SECONDS] -- decide-yesno question.txt --output answer.json

The screens never open a pane themselves (ADR 0001): whoever runs one does, and this is that. It takes the screen's
command line, has an *opener* run it in a second pane, waits, and exits with the screen's own exit status (ADR 0003: 0
answered, 1 cancelled, 2 the input is unusable, 3 nothing was asked), so the skill reads the same codes with or without
a pane. The answer itself still goes to the screen's `--output` file.

The opener is `--split`, else `$DECIDE_SPLIT`: a command that takes the shell line to run as its last argument, runs it
in a second pane and returns when that pane is closed: a split helper of the person's terminal. None ships here.

- The screen is never the opener's own process. It runs from a small script that, after the screen, writes its exit
  status to a side file (the rc file). An opener keeps a pane whose command failed open, and a screen exits 1, 2 or 3 on
  a cancel or an error, so without the wrapper a cancel would leave the pane hanging.
- The rc file is also what ends the wait: once it holds a status, an opener still running `GRACE` seconds later is ended
  (a split helper was seen never to return after its terminal connection dropped).
- A pane closed some other way leaves no status, which is a cancel: exit 1.
- A new pane does not start from the caller's environment, so the script exports the caller's `PATH`, locale and
  `DECIDE_*` variables and goes to the caller's folder first. The screens are on `PATH` once installed (`uv tool install
  --editable .`, ADR 0007 decision 19), or under `uv run`; either way the pane sees them because `decide-open` passes
  that `PATH` on.
- No pane for no one: when the keyboard has been idle for `--away-after` seconds (default 300, `inf` never; macOS
  only, unknown elsewhere), nothing is opened and the exit is 3, so the question is asked in the chat instead.
"""

import argparse
import os
import re
import shlex
import subprocess
import sys
import tempfile
from pathlib import Path

from decide.common import EXIT_CANCELLED, EXIT_OUTPUT

POLL = 0.2  # seconds between looks at the rc file while the opener runs
GRACE = 2.0  # seconds an opener has to return by itself once the rc file holds a status, before it is ended
AWAY_AFTER = 300.0  # seconds without a key or the mouse after which the person counts as away
PASS = ("PATH", "LANG", "LC_ALL", "LC_CTYPE", "VISUAL", "EDITOR", "NVIM_APPNAME")
PASS_PREFIXES = ("DECIDE_", "XDG_")
NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


class NoPane(Exception):
    """The screen cannot be shown in a pane here; the message says why. Nothing was asked."""


def idle_seconds():
    """Seconds since the last keyboard or mouse input (macOS), or None when the system cannot tell."""
    try:
        out = subprocess.run(
            ["/usr/sbin/ioreg", "-c", "IOHIDSystem", "-d", "4"], capture_output=True, text=True, timeout=5, check=False
        ).stdout
    except (OSError, subprocess.SubprocessError):
        return None
    found = re.search(r'"HIDIdleTime"\s*=\s*(\d+)', out)
    return int(found.group(1)) / 1e9 if found else None


def script_text(command, rc_path, env, cwd):
    """The script the pane runs: the caller's variables and folder, the screen, then its status in `rc_path`. The
    status is written to a temp name and renamed, so a reader never sees an empty file."""
    exports = "".join(
        f"export {name}={shlex.quote(value)}\n"
        for name, value in sorted(env.items())
        if (name in PASS or name.startswith(PASS_PREFIXES)) and NAME.match(name)
    )
    rc, tmp = shlex.quote(str(rc_path)), shlex.quote(f"{rc_path}.tmp")
    # A folder that is gone is status 3, written like any other: the script itself always ends cleanly, so the pane closes.
    return (
        f"#!/bin/sh\n{exports}if cd {shlex.quote(str(cwd))} 2>/dev/null; then {shlex.join(command)}; else (exit 3); fi\n"
        f"echo $? > {tmp} && mv {tmp} {rc}\n"
    )


def read_status(rc_path):
    """The screen's exit status from the rc file, or None while there is none."""
    try:
        return int(Path(rc_path).read_text())
    except (OSError, ValueError):
        return None


def end(proc):
    """Stop the opener if it is still running: ask, then insist."""
    if proc.poll() is None:
        proc.terminate()
        try:
            proc.wait(timeout=GRACE)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()


def run_opener(opener, line, rc_path):
    """Run the opener until its pane is closed, or until the rc file holds a status (then it has GRACE seconds to
    return). The screen's status, or None when the pane closed without one. `NoPane` when the opener cannot run or
    fails without a status."""
    try:
        proc = subprocess.Popen([*shlex.split(opener), line])
    except (OSError, ValueError) as error:
        raise NoPane(f"cannot run the split command {opener!r}: {error}") from error
    try:
        while (status := read_status(rc_path)) is None:
            try:
                code = proc.wait(timeout=POLL)
            except subprocess.TimeoutExpired:
                continue
            status = read_status(rc_path)
            if status is None and code != 0:
                raise NoPane(f"the split command {opener!r} failed with exit {code}")
            return status
        try:
            proc.wait(timeout=GRACE)
        except subprocess.TimeoutExpired:
            pass
        return status
    finally:
        end(proc)  # also on an exception (ctrl+c), as subprocess.run does


def run_in_pane(command, opener, env=os.environ, away_after=AWAY_AFTER):
    """Run `command` (argv) in a pane through `opener` and return the screen's exit status; EXIT_CANCELLED when the pane
    closed without one. `NoPane` when nothing could be asked."""
    if not opener:
        raise NoPane(
            "no way to open a pane: set DECIDE_SPLIT (or give --split) to a command that runs its last argument in a "
            "second pane and returns when the pane closes"
        )
    idle = idle_seconds()
    if idle is not None and idle >= away_after:
        raise NoPane(f"the person is away (idle {idle:.0f} s, --away-after {away_after:g}): not opening a pane")
    with tempfile.TemporaryDirectory(prefix="decide-open.") as folder:
        script, rc_path = Path(folder) / "run.sh", Path(folder) / "rc"
        script.write_text(script_text(command, rc_path, env, Path.cwd()), encoding="utf-8")
        # `/bin/sh <file>`: no quoting for the opener's own command parser, nothing for the person's shell to read
        status = run_opener(opener, f"/bin/sh {shlex.quote(str(script))}", rc_path)
    return EXIT_CANCELLED if status is None else status


def seconds(text):
    """An `--away-after` value: seconds, or `inf` for never."""
    try:
        return float(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{text!r} is not a number of seconds") from None


def parser():
    p = argparse.ArgumentParser(
        prog="decide-open",
        usage="decide-open [--split CMD] [--away-after SECONDS] -- SCREEN [ARGS...]",
        description="Run a screen (decide-yesno, decide-choose, decide-bisect, decide-rank) in a split pane and wait for it. "
        "Exits with the screen's own status: 0 answered, 1 cancelled (or the pane was closed), 2 the input is "
        "unusable, 3 nothing was asked (no way to open a pane, the person is away, no terminal).",
        epilog="The screen's answer is in the file given to its --output. The pane sees this command's PATH, locale and "
        "DECIDE_* variables, and starts in the current folder.",
    )
    p.add_argument(
        "--split",
        metavar="CMD",
        default=os.environ.get("DECIDE_SPLIT"),
        help="the opener: a command that takes a shell line as its last argument, runs it in a second pane and "
        "returns when the pane closes (default: $DECIDE_SPLIT)",
    )
    p.add_argument(
        "--away-after",
        metavar="SECONDS",
        type=seconds,
        default=os.environ.get("DECIDE_AWAY_AFTER", str(AWAY_AFTER)),  # a string default goes through `type` too
        help=f"idle seconds after which the person counts as away and no pane is opened (default {AWAY_AFTER:g}, or "
        "$DECIDE_AWAY_AFTER; inf for never)",
    )
    p.add_argument("command", nargs="+", metavar="SCREEN", help="the screen and its arguments, after a `--`")
    return p


def run(argv):
    """The command with `argv` as its arguments: its exit status."""
    args = parser().parse_args(argv)
    try:
        return run_in_pane(args.command, args.split, away_after=args.away_after)
    except NoPane as why:
        print(f"decide-open: {why}", file=sys.stderr)
        return EXIT_OUTPUT


def main():
    sys.exit(run(sys.argv[1:]))


if __name__ == "__main__":
    main()
