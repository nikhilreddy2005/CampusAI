import argparse
import json
from pathlib import Path
from . import config
from .catalog import ingest

def main():
    parser = argparse.ArgumentParser(description="CampusAI local tools")
    subs = parser.add_subparsers(dest="command",required=True)
    p = subs.add_parser("ingest")
    p.add_argument("manifest",type=Path)
    e = subs.add_parser("evaluate")
    e.add_argument("benchmark",type=Path)
    e.add_argument("--mode",choices=["verified","demo","reference","research"],default="verified")
    e.add_argument("--generate",action="store_true")
    args = parser.parse_args()
    if args.command == "ingest":
        print(json.dumps(ingest(args.manifest,config.DB),indent=2))
    else:
        from .evaluation import evaluate
        print(json.dumps(evaluate(args.benchmark,args.mode,args.generate),indent=2))

if __name__ == "__main__":
    main()
