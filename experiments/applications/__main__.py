"""Run the fixed application plan or check and recover an existing journal offline."""
import argparse
from pathlib import Path

from .bundle import check, create


def main(*, protected_root=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="fresh output directory, or existing report for --check")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="replay and compare every file without execution")
    mode.add_argument("--recover", metavar="SOURCE", type=Path, help="render from SOURCE without execution")
    args = parser.parse_args()
    if protected_root is not None and args.directory.resolve().is_relative_to(protected_root):
        parser.error("keep reports outside the kit directory")
    try:
        if args.check:
            print("Consistent bundle", check(args.directory, notify=print))
        else:
            create(args.directory, args.recover, notify=print)
            print("Report written to", args.directory / "index.html")
    except (OSError, ValueError, TypeError, LookupError, ArithmeticError, RecursionError, AttributeError) as exc:
        parser.exit(1, f"Report operation failed ({type(exc).__name__}). "
                       "Check inputs and use a fresh destination for recovery.\n")


if __name__ == "__main__":
    main()
