import argparse
import re
import subprocess
import sys
import time
from pathlib import Path


COMMAND = "!cmd stop"
READY_PATTERN = (
    r"^(?:\s*\[[^\]\r\n]+\])*\s*:?\s*"
    r"(?:server (?:is (?:now )?(?:on(?:line)?|running|ready|up)|"
    r"(?:has )?started(?: successfully)?)(?: on port \d+)?[.!]?\s*$"
    r"|Done \([\d.]+s\)!\s*(?:For help,.*)?$)"
)


def follow_log(path):
    with path.open("rb") as log:
        end = log.seek(0, 2)
        if end:
            log.seek(-1, 2)
            skip_partial_line = log.read(1) != b"\n"
        else:
            skip_partial_line = False
        print(f"Watching new lines in {path}", file=sys.stderr, flush=True)

        pending = bytearray()
        while True:
            chunk = log.readline()
            if not chunk:
                time.sleep(0.2)
                continue
            pending.extend(chunk)
            if chunk.endswith(b"\n"):
                if not skip_partial_line:
                    yield pending.decode("utf-8", errors="replace")
                pending.clear()
                skip_partial_line = False


def paste_command(keyboard):
    subprocess.run(
        ["clip.exe"],
        input=COMMAND.encode("ascii"),
        creationflags=subprocess.CREATE_NO_WINDOW,
        check=True,
    )
    keyboard.hotkey("ctrl", "v")


def main():
    parser = argparse.ArgumentParser(
        description="Watch console output and paste !cmd stop on the first ready message."
    )
    parser.add_argument("--log", type=Path, help="Follow new lines in an existing UTF-8 console log.")
    parser.add_argument(
        "--ready-pattern",
        default=READY_PATTERN,
        help="Override the case-insensitive regular expression for a ready line.",
    )
    parser.add_argument("--dry-run", action="store_true", help="Print the command when a line matches.")
    args = parser.parse_args()
    if args.log is None and sys.stdin.isatty():
        parser.error("pass --log PATH or pipe live console output into the script")
    try:
        ready = re.compile(args.ready_pattern, re.IGNORECASE)
    except re.error as error:
        parser.error(f"invalid --ready-pattern: {error}")

    if not args.dry_run:
        if sys.platform != "win32":
            parser.error("pasting into the active window requires Windows")
        try:
            import pyautogui
        except ImportError:
            parser.error("install PyAutoGUI with python -m pip install pyautogui")

    lines = follow_log(args.log) if args.log is not None else sys.stdin
    try:
        for line in lines:
            if not ready.search(line.rstrip("\r\n")):
                continue
            if args.dry_run:
                print(COMMAND)
            else:
                try:
                    paste_command(pyautogui)
                except (subprocess.CalledProcessError, pyautogui.FailSafeException) as error:
                    print(f"Could not paste the command: {error}", file=sys.stderr)
                    return 1
                print("Ready message detected. Sent Ctrl+V to the active window.", file=sys.stderr)
            return 0
    except OSError as error:
        print(error, file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 130
    finally:
        if args.log is not None:
            lines.close()

    print("Console output ended before a ready message matched.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
