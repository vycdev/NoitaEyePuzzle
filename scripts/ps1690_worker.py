"""Practice-only worker entry with explicit paths and a single numerical thread."""

import ctypes
from pathlib import Path
import sys

from ps1690_runtime import WORK
from fm1577_common import read, write
from sm1645_prefix import restrict_worker


def main():
    mode, destination, stop, *args = sys.argv[1:]
    output, stop = Path(destination), float(stop)
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    if mode in ("smooth", "random", "finish"):
        from sf1683_worker import main as prefix_worker
        prefix_worker()
        return
    from ps1690_search import HIST, LIB, fallback, stock_pool, archive_pool, repair_pool, fallback_pool
    from ps1690_stream import PoolTimeout
    allowed = [output, output.with_suffix(".json.tmp"), output.with_suffix(".pool"),
               *(LIB / f"{name}.dylib" for name in ("stock", "trace", "deadline", "diagnosis", "reopen")),
               *(HIST / f"model_{lang}.ngram.gz" for lang in ("en", "fi")),
               output.with_suffix(".hits"), output.with_suffix(".counts"),
               *(output.with_name(f"{output.stem}-row{row}").with_suffix(ext)
                 for row in range(27) for ext in (".hits", ".counts")),
               *(output.with_suffix(ext) for ext in (".hits", ".counts"))]
    if mode == "tiny":
        from ps1690_checks import tiny
        restrict_worker(allowed + [LIB/"tiny-reference.bin", LIB/"reference/trace.dylib",
                                   LIB/"reference/deadline.dylib"])
        write(output, tiny(stop))
        return
    request = Path(args[0])
    restrict_worker(allowed + list(map(Path, args)))
    fallback.WORK, fallback.LIBRARY = WORK, LIB / "reopen.dylib"
    try:
        data = read(request)
        if mode == "pool":
            result = stock_pool(data, output, stop)
        elif mode == "archive":
            result = archive_pool(data, read(args[1]), args[2], output, stop)
        elif mode == "pair":
            result = repair_pool(data, output, Path(args[1]), stop)
        elif mode == "backbone":
            result = fallback.backbone(data["packet"], data["key"], output, stop, data["per_row_seconds"])
        elif mode == "one":
            result = fallback_pool(data, output, stop)
        else:
            raise ValueError(mode)
        write(output, result)
    except PoolTimeout:
        if not output.is_file():
            write(output, dict(status="TIME_CAP"))


if __name__ == "__main__":
    main()
