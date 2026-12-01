import argparse
import json

from . import core


def main():
    ap = argparse.ArgumentParser(prog="planning_capture")
    ap.add_argument("capture", nargs="?", help="capture JSON file (default: bundled scoped fixture)")
    ap.add_argument("--compare", action="store_true", help="compare against the unscoped all-unknown fixture")
    a = ap.parse_args()
    out = core.compare(a.capture) if a.compare else core.baseline(a.capture)
    print(json.dumps(out, indent=2))


main()
