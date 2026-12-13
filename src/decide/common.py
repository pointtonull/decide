"""What every screen of `decide` shares: where the question comes from, how the answer leaves, and the guard that
keeps a stray key from answering.

A screen is a plain CLI (ADR 0001): the text to show comes in as a file or on stdin, the result goes out as a JSON file
(`--output`), and the exit code says how it went:

  0  answered: the result file holds the answer
  1  cancelled (q, esc, ctrl+c): nothing is written
  2  the input is unusable: unreadable, empty, or nothing to read
  3  the output or the terminal is unusable: nothing was asked

The screen never opens a pane itself; whoever runs it (the skill) does, and blocks until it exits.
"""

import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from rich.text import Text
from textual.app import App, SuspendNotSupported

EXIT_ANSWERED = 0
EXIT_CANCELLED = 1
EXIT_INPUT = 2
EXIT_OUTPUT = 3

# Keys are ignored for this long after the screen appears: a `y` or `n` still in flight from the pane before (or typed
# into the editor just then) must not answer for the person. Same guard as `f.sort_human_tui` (F_SORT_HUMAN_TUI_ARM).
ARM_SECONDS = float(os.environ.get("DECIDE_ARM", "0.6"))

DARK = """
Screen { background: #0c0c0c; color: #eeeeee; align: center middle; }
#card { width: 80%; max-width: 100; height: auto; padding: 1 2; background: #141414; border: round #444444; }
#keys { width: 80%; max-width: 100; height: auto; padding: 1 1 0 1; color: #888888; }
"""


def hint(keys):
    """The line of keys under a screen: `(key, what it does)` pairs, the key in bold."""
    out = Text()
    for key, what in keys:
        out.append(key, style="bold #cccccc")
        out.append(f" {what}   ")
    return out


def editor_command():
    """The editor, as argv: $VISUAL, else $EDITOR, else nvim. A pane may have started without the shell's environment,
    so a missing variable is not an error. Same order as `f.sort_human_tui` (ADR 0002)."""
    return shlex.split(os.environ.get("VISUAL") or os.environ.get("EDITOR") or "") or ["nvim"]


class Unusable(Exception):
    """The input or the output cannot be used; `code` is the exit code and the message says why."""

    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


class ArmedApp(App[dict]):
    """An app whose keys count only once `armed`. It exits with a result dict, or with None when cancelled.

    The clock starts when the screen mounts (the base `on_mount` runs next to the subclass's own). `arm()` starts it
    again: call it when something else has had the keyboard, such as an editor."""

    def __init__(self, arm=ARM_SECONDS):
        super().__init__()
        self.arm_seconds = arm
        self.ready_at = None

    def on_mount(self):
        self.arm()

    def arm(self):
        self.ready_at = time.monotonic() + self.arm_seconds

    @property
    def armed(self):
        return self.ready_at is not None and time.monotonic() >= self.ready_at

    def action_cancel(self):
        self.exit(None)

    def edit_options(self, question, context, options, parse=None):
        """The `(question, context, options)` after the person has edited them in the editor, or None when nothing is
        to change: the editor failed (`:cq`), the text is no choice (`parse` refuses it: the reason is in a toast) or
        nothing differs. `parse` is what reads the text back (default `parse_options`; choose adds its cap of 24).

        Arms again, whatever it returns: the keys typed in the editor's last moments must not answer."""
        edited = self.edit_text(join_options(question, context, options), "options.md")
        self.arm()
        if edited is None:
            return None
        if not edited.strip():
            self.notify("the edited text is empty: kept the old options")
            return None
        try:
            new = (parse or parse_options)(edited)
        except Unusable as error:
            self.notify(f"kept the old options: {error}", severity="warning", markup=False)
            return None
        return None if new == (question, context, list(options)) else new

    def edit_text(self, text, name="text.md"):
        """`text` after the person has edited it in the editor, or None when nothing came of it: the editor could not
        run, or it failed (`:cq`). The app is suspended meanwhile: the editor has this pane's terminal until it exits,
        and the screen is drawn again after. This is the only place the `[e]` key touches the terminal, so a test
        replaces it. The reason for a None goes to `self.notify`.

        Keys typed in the editor's last moments (`:wq` and its enter) must not answer: the caller calls `arm()` once
        this returns, whatever it returned."""
        with tempfile.TemporaryDirectory(prefix="decide.") as tmp:
            path = os.path.join(tmp, name)
            Path(path).write_text(text, encoding="utf-8")
            run = failure = None
            try:
                with self.suspend():
                    # Caught inside the block: `suspend` has no `finally`, so an exception leaving it would skip the
                    # resume and leave the screen dead.
                    try:
                        run = subprocess.run([*editor_command(), path])
                    except (OSError, ValueError) as error:
                        failure = error
            except SuspendNotSupported as error:
                failure = error
            if run is None:
                self.notify(f"cannot run the editor ({failure})", severity="error", markup=False)
                return None
            if run.returncode:
                self.notify("edit cancelled")
                return None
            try:
                return Path(path).read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError) as error:
                self.notify(f"cannot read the edited text ({error})", severity="error", markup=False)
                return None


def read_text(source):
    """The text to show: the file at `source`, or stdin when it is `-`. Empty text is no question."""
    try:
        text = sys.stdin.read() if source == "-" else Path(source).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        raise Unusable(EXIT_INPUT, f"cannot read {source}: {error}") from error
    if not text.strip():
        raise Unusable(EXIT_INPUT, f"{'stdin' if source == '-' else source} is empty: nothing to ask")
    return text.strip()


BULLET = re.compile(r"^\s*[-*+](?:\s+(.*?))?\s*$")  # `- x`, and a bare `-` (an empty option, refused); not `---`


def parse_options(text):
    """The text as `(question, context, options)` for the screens that take a list: the first line is the question,
    every bullet line (`- `, `* `, `+ `) an option in order, any other line context. `Unusable` (exit 2) when it is
    not a choice: fewer than two options, an empty or repeated one, or a bullet where the question should be. Whether
    there are too many is the screen's to say."""
    first, *rest = text.strip().splitlines()
    if BULLET.match(first):
        raise Unusable(EXIT_INPUT, "the first line is the question, not an option")
    context, options = [], []
    for line in rest:
        bullet = BULLET.match(line)
        if bullet is None:
            context.append(line)
            continue
        option = " ".join((bullet.group(1) or "").split())
        if not option:
            raise Unusable(EXIT_INPUT, f"option {len(options) + 1} is empty")
        if option in options:
            raise Unusable(EXIT_INPUT, f"the option {option!r} is there twice")
        options.append(option)
    if len(options) < 2:
        raise Unusable(EXIT_INPUT, f"{len(options)} option{'s' * (len(options) != 1)}: a choice needs two or more")
    return first.strip(), "\n".join(context).strip(), options


def join_options(question, context, options):
    """What `parse_options` takes apart, as the text the person edits: the question, the context (when there is any) and
    the options as bullets, a blank line between the parts."""
    parts = [question, context, "\n".join(f"- {option}" for option in options)]
    return "\n\n".join(part for part in parts if part)


def reattach_terminal():
    """Point the keyboard (fd 0) at the terminal when stdin is not one.

    Textual reads keys from fd 0. After the question came in on a pipe, or when the pane was started with stdin
    redirected, that fd is no terminal and the screen would never see a key. It is also the fd an editor started by
    the screen inherits. Done by the entry point only: tests run the app headless."""
    if sys.stdin is not None and sys.stdin.isatty():
        return
    try:
        fd = os.open("/dev/tty", os.O_RDONLY)
    except OSError as error:
        raise Unusable(EXIT_OUTPUT, f"stdin is not a terminal and /dev/tty cannot be opened ({error})") from error
    os.dup2(fd, 0)
    os.close(fd)


def check_output(path):
    """Fail now, before anything is asked, when the answer would have nowhere to go."""
    parent = Path(path).resolve().parent
    if not parent.is_dir() or not os.access(parent, os.W_OK):
        raise Unusable(EXIT_OUTPUT, f"cannot write {path}: {parent} is not a writable folder")


def write_result(path, result):
    """The result as JSON at `path`, replaced whole (a reader never sees half a file)."""
    path = Path(path)
    handle, tmp = tempfile.mkstemp(dir=path.resolve().parent, prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as out:
            json.dump(result, out, ensure_ascii=False, indent=2)
            out.write("\n")
        os.replace(tmp, path)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def run_app(app, output):
    """Run the screen, write what it returns to `output`, and say how it went (an exit code)."""
    result = app.run(mouse=False)  # only keys answer: the terminal is never asked to report the mouse
    if result is None:
        return EXIT_CANCELLED
    try:
        write_result(output, result)
    except OSError as error:
        # The person has answered: do not lose it. The terminal is back to normal, so say it where it can be read.
        print(f"decide: cannot write {output}: {error}", file=sys.stderr)
        print(json.dumps(result, ensure_ascii=False), file=sys.stderr)
        return EXIT_OUTPUT
    return EXIT_ANSWERED
