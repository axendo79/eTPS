"""Run the fixed development plan once and write a fresh local report directory."""
import argparse
from pathlib import Path

from experiments.instrumentation.evidence import encode
from .report import collect, html


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    args.directory.mkdir(exist_ok=False)
    artifacts = {}
    data = collect(artifacts)
    for task, raw in artifacts.items():
        ext = ".stl" if task.startswith("cad") else ".txt"
        with (args.directory / (task + ext)).open("xb") as artifact:
            artifact.write(raw)
    for name, text in (("report.json", encode(data)+"\n"), ("index.html", html(data))):
        with (args.directory / name).open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(text)
    print("Report written to", args.directory / "index.html")


if __name__ == "__main__":
    main()
