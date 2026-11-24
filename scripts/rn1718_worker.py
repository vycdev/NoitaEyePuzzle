"""Single-worker entry points for the practice panel and opened diagnostics."""
from pathlib import Path
import sys

import hf1715_worker as inherited


def main(mode, *args):
    if mode == "diagnose":
        from rn1718_oracle import diagnose

        diagnose(*map(Path, args))
    elif mode == "rename":
        from rn1718_names import run

        run(*map(Path, args))
    elif mode == "generate":
        from rn1718_packets import draw

        draw(*map(Path, args))
    else:
        inherited.main(mode, *args)


if __name__ == "__main__":
    main(*sys.argv[1:])
