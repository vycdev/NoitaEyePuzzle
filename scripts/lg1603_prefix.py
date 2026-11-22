"""Run the existing exact prefix worker on a task-local cropped packet."""

from pathlib import Path
import sys

from cf1583_worker import main


if __name__ == "__main__":
    output, stop, path = sys.argv[1:]
    main("prefix", Path(path), Path(output), float(stop), None)
