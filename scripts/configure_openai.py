"""Store the dedicated pilot key without shell history, command arguments or echo."""
import argparse
import getpass
from pathlib import Path
import sys
import warnings

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from travel_planner.config import load_pilot_key, save_pilot_key


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if not args.check:
        if not sys.stdin.isatty():
            raise SystemExit("Interactive Terminal required.")
        with warnings.catch_warnings():
            warnings.simplefilter("error", getpass.GetPassWarning)
            save_pilot_key(getpass.getpass("Dedicated OpenAI project key (hidden): ").strip())
    load_pilot_key()
    print("Private project key configured. API access has not been tested.")


if __name__ == "__main__":
    try:
        main()
    except FileNotFoundError:
        sys.exit("Missing project key. Run setup without --check.")
    except (ValueError, RuntimeError, OSError, EOFError, KeyboardInterrupt, getpass.GetPassWarning):
        sys.exit("Invalid project key format or unsafe private storage. Check owner permissions.")
