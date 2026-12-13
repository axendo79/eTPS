"""Generate a local, synthetic operational report. Output files are exclusive-create."""
import argparse
from pathlib import Path
import sys

from experiments.instrumentation.evidence import encode
from .artifacts import block_obj, valid_block
from .demo import study
from .report import markdown


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="retain exact values and evidence classes")
    parser.add_argument("--profile", action="store_true", help="meter only the local simulator process")
    parser.add_argument("--output", type=Path, help="new report file, defaults to stdout")
    parser.add_argument("--cad-out", type=Path, help="export and check a new sample OBJ file")
    args = parser.parse_args()
    data = study(profile=args.profile)
    text = encode(data) + "\n" if args.json else markdown(data)
    if args.cad_out:
        with args.cad_out.open("xb") as stream:
            stream.write(block_obj())
        if not valid_block(args.cad_out.read_bytes()):
            parser.error("CAD artifact failed verification")
    if args.output:
        with args.output.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(text)
    else:
        sys.stdout.buffer.write(text.encode("utf-8"))


if __name__ == "__main__":
    main()
