"""Offline operator bookkeeping. Never read an API key or reset the ledger."""
import argparse
import hashlib
from pathlib import Path
from travel_planner.application.inference_budget import reconcile, report, settle, Usage
from travel_planner.repositories.inference_ledger import Ledger


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["init","reconcile","report","receipt"])
    parser.add_argument("--project")
    parser.add_argument("--rate")
    parser.add_argument("--verified-credit-isolation", action="store_true")
    parser.add_argument("--attempt")
    parser.add_argument("--usage", nargs=3, type=int)
    for name in ("prior","available","expires"):
        parser.add_argument("--"+name, type=int)
    args = parser.parse_args()
    ledger = Ledger(Path.home()/".trotters-inference")
    if args.action in ("init","reconcile"):
        if not args.project:
            parser.error("Dedicated project required")
        project = hashlib.sha256(args.project.encode()).hexdigest()
        if args.action == "init":
            ledger.initialize(project)
        else:
            reconcile(ledger,project,args.prior,args.available,args.expires,args.rate,
                      isolated=args.verified_credit_isolation)
    if args.action == "receipt":
        if not args.attempt or not args.usage:
            parser.error("Verified attempt and token counts required")
        settle(ledger,args.attempt,Usage(*args.usage))
    print(report(ledger))


if __name__ == "__main__":
    main()
