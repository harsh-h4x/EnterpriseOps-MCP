import argparse
import json
import sys
from .core import analyze, InputError, MAX_BYTES

def _read(path):
    with open(path, "rb") as stream:
        return stream.read(MAX_BYTES+1)

def main():
    parser=argparse.ArgumentParser(description="Offline review of explicit SBOM and policy files")
    parser.add_argument("sbom")
    parser.add_argument("policy")
    parser.add_argument("--summary", action="store_true")
    args=parser.parse_args()
    try:
        report=analyze(_read(args.sbom),_read(args.policy),include_rows=not args.summary)
    except (OSError, InputError):
        print("Input error: check file accessibility, supported format and policy.",file=sys.stderr)
        return 2
    print(json.dumps(report, ensure_ascii=True, sort_keys=True))
    return 0 if report["decision"]=="allow" else 1
