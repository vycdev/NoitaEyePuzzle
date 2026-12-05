"""Extract the three audited normalizers used by the bundle executable."""
import json
from pathlib import Path
import sys


def main():
    source, destination = map(Path, sys.argv[1:])
    data = json.loads(source.read_text())
    laws = data["inclusion_exclusion"]
    values = (data["shared_mixture"], laws["equal weight"], laws["independent panel rates"])
    destination.write_text(" ".join(map(str, values)) + "\n")


if __name__ == "__main__":
    main()
