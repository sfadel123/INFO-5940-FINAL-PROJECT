"""Private setup or one explicitly requested, authenticated Tavily check."""
import argparse
import getpass
import os
import sys
import warnings
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from travel_planner.tavily_config import ConfigurationError, key_path, resolve, save_key


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    checks = parser.add_mutually_exclusive_group()
    checks.add_argument("--check", action="store_true", help="Check local configuration only")
    checks.add_argument("--verify-auth", action="store_true", help="Check account access without a search")
    checks.add_argument("--verify", action="store_true", help="Make one basic search, one result")
    parser.add_argument("--replace", action="store_true", help="Replace the stored key using a hidden prompt")
    args = parser.parse_args()
    if args.replace or not (args.check or args.verify or args.verify_auth):
        if key_path().exists() and not args.replace:
            raise ConfigurationError("A private file already exists. Use --check or explicitly --replace.")
        key = os.environ.get("TAVILY_API_KEY") if not args.replace else None
        if not key:
            if not sys.stdin.isatty():
                raise ConfigurationError("Use an interactive Terminal for hidden input.")
            with warnings.catch_warnings():
                warnings.simplefilter("error", getpass.GetPassWarning)
                key = getpass.getpass("Existing Tavily key (hidden): ")
        save_key(key.strip())
        print("Saved private Tavily configuration. Restart existing servers to load it.")
        if "TAVILY_API_KEY" in os.environ:
            print("The exported environment takes priority. Unset it to test the private file.")
    key, source = resolve()
    if not key:
        raise ConfigurationError("Authenticated search unavailable (" + source + "). Run python3.12 scripts/configure_tavily.py for setup or check offline flags.")
    print("Authenticated Tavily configured via " + source + ".")
    if args.verify or args.verify_auth:
        from travel_planner.adapters.search import TavilySearch
        provider = TavilySearch()
        if provider.mode != "authenticated":
            raise ConfigurationError("Authenticated search required.")
        if args.verify_auth:
            provider.verify_authentication()
            print("Authenticated Tavily account access verified. No search requested.")
            return
        provider.search("Louvre museum Paris", limit=1, timeout=30)
        print("Authenticated Tavily search succeeded.")


if __name__ == "__main__":
    try:
        main()
    except ConfigurationError as error:
        sys.exit(str(error))
    except (EOFError, KeyboardInterrupt, getpass.GetPassWarning, OSError):
        sys.exit("Private setup failed. Check Terminal and local file permissions.")
    except Exception as error:
        from travel_planner.adapters.search import SearchError
        sys.exit(str(error) if isinstance(error, SearchError) else "Tavily check failed.")
