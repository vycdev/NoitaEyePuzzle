"""Run the bounded synthetic self-extension experiment."""

import sys

from ft1578_runtime import environment, interruptible
from sx1825_inputs import WORK, stage0


def main():
    environment(WORK / "tmp")
    interruptible()
    for action in sys.argv[1:]:
        if action == "stage0":
            stage0()
        elif action == "stage1":
            from sx1825_checks import stage1

            stage1()
        elif action == "stage2":
            from sx1825_pilot import stage2

            stage2()
        else:
            raise SystemExit("Use stage0, stage1 or stage2")


if __name__ == "__main__":
    main()
