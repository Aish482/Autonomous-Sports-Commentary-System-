from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from app.etl.cricsheet_ingest import load_match_directory, load_match_file


def main() -> None:
    parser = argparse.ArgumentParser(description="Load Cricsheet JSON match data into PostgreSQL")
    parser.add_argument("path", help="JSON match file or directory containing JSON files")
    args = parser.parse_args()

    if args.path.endswith(".json"):
        loaded = [load_match_file(args.path)]
    else:
        loaded = load_match_directory(args.path)

    for match_id, delivery_count in loaded:
        print(f"Loaded {match_id}: {delivery_count} deliveries")


if __name__ == "__main__":
    main()
