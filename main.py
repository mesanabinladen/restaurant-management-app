"""CLI: python main.py --headless reservations.json (or use '-' for stdin)."""
import argparse
import json
import sys
from pathlib import Path

if __package__:
    from .planner import load_tables, plan_tables
else:
    from planner import load_tables, plan_tables


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--headless", metavar="JSON", help="Reservation list JSON file, or - for stdin")
    parser.add_argument("--tables", help="Alternative tables.json")
    parser.add_argument("--max-states", type=int, default=50000)
    args = parser.parse_args()
    if args.headless is None:
        if __package__:
            from .gui import run
        else:
            from gui import run
        run()
        return
    try:
        if args.headless == "-":
            reservations = json.load(sys.stdin)
        else:
            reservations = json.loads(Path(args.headless).read_text(encoding="utf-8"))
        result = plan_tables(reservations, load_tables(args.tables), max_states=args.max_states)
        print(json.dumps(result, ensure_ascii=False))
    except (ValueError, OSError, TypeError) as exc:
        parser.exit(2, f"Errore: {exc}\n")


if __name__ == "__main__":
    main()
