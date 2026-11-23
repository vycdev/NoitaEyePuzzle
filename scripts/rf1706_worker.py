"""Run the inherited practice workers or the bounded pair worker."""

import ctypes
from pathlib import Path
import sys

from rf1706_runtime import WORK
from fm1577_common import read, write
from sm1645_prefix import restrict_worker


def main():
    mode, name, stop, *args = sys.argv[1:]
    output, stop = Path(name), float(stop)
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    if mode in ("smooth", "random", "finish"):
        from sf1683_worker import main as prefix_worker
        prefix_worker()
        return
    from ps1690_search import HIST, fallback, stock_pool, archive_pool, fallback_pool
    from ps1690_stream import PoolTimeout, Readings
    import fb1701_search as floor_search
    import fb1701_bound as bound
    LIB = WORK/"tmp"
    floor_search.LIB = bound.LIB = LIB
    from rf1706_search import repair
    import ps1690_search as search
    search.LIB = LIB
    fallback.WORK, fallback.LIBRARY = WORK, LIB/"reopen.dylib"
    common = [output, output.with_suffix(".json.tmp"), output.with_suffix(".pool"),
              output.with_suffix(".counts"), output.with_suffix(".hits"),
              *(LIB/f"{name}.dylib" for name in ("stock", "trace", "deadline", "diagnosis", "reopen", "top", "floor", "rankfloor")),
              *(HIST/f"model_{language}.ngram.gz" for language in ("en", "fi")),
              *(output.with_name(f"{output.stem}-row{r}").with_suffix(x)
                for r in range(27) for x in (".counts", ".hits"))]
    restrict_worker(common + list(map(Path, args)))
    try:
        if mode == "tiny":
            from fb1701_checks import tiny
            result = tiny(stop)
        elif mode == "fused-tiny":
            from rf1706_checks import tiny
            result = tiny(stop)
        elif mode == "stock-ranks":
            from rf1706_checks import stock_ranks
            result = stock_ranks(read(args[0]), Readings.load(Path(args[1])), stop)
        elif mode == "materialized":
            from tk1693_checks import materialized_top
            result = materialized_top(read(args[0]), stop)
        elif mode == "diagnostic":
            from tk1693_checks import diagnostic
            result = diagnostic(read(args[0]), stop)
        elif mode == "known":
            from tk1693_checks import known
            result = known(read(args[0]), read(args[1]))
        else:
            data = read(args[0])
            if mode == "pool":
                result = stock_pool(data, output, stop)
            elif mode == "archive":
                result = archive_pool(data, read(args[1]), args[2], output, stop)
            elif mode == "legacy":
                from unittest.mock import patch
                import tk1693_search as legacy
                with patch.object(legacy, "LIB", LIB):
                    result = legacy.repair(data, output, Path(args[1]), stop)
            elif mode == "blocker":
                result = floor_search.repair(data, output, Path(args[1]), stop, floor_seconds=900)
            elif mode in ("pair", "archived", "silence"):
                result = repair(data, output, Path(args[1]), stop, silence_only=mode == "silence",
                                archived=mode != "pair")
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
