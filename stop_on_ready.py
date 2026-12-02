import argparse
from contextlib import suppress
import re
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser(
        description="Launch a local server and stop it once its console reports readiness."
    )
    parser.add_argument(
        "--ready-pattern",
        default=r"\bserver is on\s*$",
        help="Case-insensitive regex for the server's ready line (default: server is on).",
    )
    parser.add_argument("server", nargs=argparse.REMAINDER, help="Server executable and arguments.")
    args = parser.parse_args()
    command = args.server[1:] if args.server[:1] == ["--"] else args.server
    if not command:
        parser.error("supply the server launch command after --")
    try:
        ready_pattern = re.compile(args.ready_pattern, re.IGNORECASE)
    except re.error as error:
        parser.error(f"invalid --ready-pattern: {error}")

    try:
        server = subprocess.Popen(
            command,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except OSError as error:
        print(f"Could not start the server: {error}", file=sys.stderr)
        return 1

    stop_attempted = False
    stop_sent = False
    with server:
        for line in server.stdout:
            print(line, end="", flush=True)
            if stop_attempted or not ready_pattern.search(line):
                continue
            stop_attempted = True
            try:
                server.stdin.write("stop\n")
                server.stdin.flush()
            except OSError as error:
                with suppress(OSError):
                    server.stdin.close()
                print(f"Could not send stop: {error}", file=sys.stderr, flush=True)
                continue
            stop_sent = True
            print("Ready line matched. Sent stop to the server console.", file=sys.stderr, flush=True)

    if not stop_attempted:
        print("The server exited before a ready line matched.", file=sys.stderr)
    return server.returncode or int(not stop_sent)


if __name__ == "__main__":
    sys.exit(main())
