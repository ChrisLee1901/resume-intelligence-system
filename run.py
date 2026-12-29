import argparse
import sys
from pathlib import Path

from ris import config

# command -> ((flag, check for input paths), ...), needs API key
COMMANDS = {
    "extract": ((("--input", Path.is_dir), ("--output", None)), True),
    "index": ((("--input", Path.is_dir),), True),
    "ask": ((("--questions", Path.is_file), ("--output", None)), True),
    "eval": ((("--labels", Path.is_dir), ("--output", None)), False),
}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(prog="run.py", description="Resume Intelligence System")
    sub = parser.add_subparsers(dest="command", required=True)
    for name, (flags, _) in COMMANDS.items():
        command = sub.add_parser(name)
        for flag, _check in flags:
            command.add_argument(flag, required=True, type=Path)
        if name == "eval":
            command.add_argument("--live", action="store_true", help="call the API even if a response is recorded")
            command.add_argument("--record", action="store_true", help="copy the responses used into recordings/")
    args = parser.parse_args()

    flags, needs_key = COMMANDS[args.command]
    for flag, check in flags:
        path = getattr(args, flag[2:])
        if check and not check(path):
            kind = "directory" if check is Path.is_dir else "file"
            sys.exit(f"error: {flag} {kind} not found: {path}")
    if needs_key or getattr(args, "live", False):
        try:
            cfg = config.load()
        except (OSError, ValueError) as e:
            sys.exit(f"error: cannot read settings: {e}")
        if not cfg["GEMINI_API_KEY"]:
            sys.exit("error: GEMINI_API_KEY is not set. Copy .env.example to .env and put your key in it.")
    if args.command == "extract":
        from ris import extract  # heavy imports, not needed for --help

        try:
            sys.exit(1 if extract.extract_folder(args.input, args.output) else 0)
        except OSError as e:
            sys.exit(f"error: cannot write output: {e}")
    if args.command == "index":
        from ris import gemini, retrieve

        try:
            sys.exit(1 if retrieve.index_folder(args.input) else 0)
        except (OSError, gemini.ApiError) as e:
            sys.exit(f"error: cannot build the index: {e}")
    if args.command == "ask":
        from ris import answer, retrieve

        if not (retrieve.INDEX / retrieve.FILE).is_file():
            sys.exit("error: no index yet. Run first: python run.py index --input <dir>")
        try:
            sys.exit(1 if answer.answer_file(args.questions, args.output, retrieve.INDEX) else 0)
        except (OSError, ValueError) as e:
            sys.exit(f"error: cannot answer the questions: {e}")
    if args.command == "eval":
        from ris import evaluate, gemini

        try:
            evaluate.run(args.labels, args.output, live=args.live, record=args.record)
        except (OSError, ValueError, LookupError, gemini.ApiError) as e:
            sys.exit(f"error: cannot evaluate: {' '.join(str(e).split())}")


if __name__ == "__main__":
    main()
