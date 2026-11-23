"""Single-threaded practice child, with exact input paths and frozen worker reuse."""

import ctypes
from pathlib import Path
import sys

from pr1688_runtime import WORK
from fm1577_common import read, write
from sm1645_prefix import restrict_worker


def main():
    mode, path, stop, *inputs = sys.argv[1:]
    output, deadline = Path(path), float(stop)
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    if mode not in ("pool", "pair", "tiny-pair", "diagnose", "backbone", "one", "probe-pair"):
        from sf1683_worker import main as frozen_worker
        frozen_worker()
        return
    from pr1688_search import HIST, union
    library = WORK / "tmp/deadline.dylib"
    allowed = [output, output.with_suffix(".json.tmp"), library, library.with_name("trace.dylib"),
               *(Path(p) for p in inputs[:1]),
               *(HIST / f"model_{lang}.ngram.gz" for lang in ("en", "fi"))]
    if mode == "pool":
        from sr1652_pool import run
        import sr1652_pool as pool

        pool.WORK = WORK
        allowed.extend(output.with_suffix(ext) for ext in (".hits", ".counts"))
        allowed.extend(WORK / "tmp" / f"{name}.dylib" for name in ("sweep", "replay"))
        restrict_worker(allowed)
        run(Path(inputs[0]), output, deadline)
    elif mode == "pair":
        stock_output = Path(inputs[1])
        restrict_worker(allowed + [stock_output.with_suffix(".hits"), stock_output.with_suffix(".one"), stock_output,
                                   library.with_name("diagnosis.dylib"),
                                   output.with_suffix(".hits"), output.with_suffix(".counts"),
                                   output.with_suffix(".members"), output.with_suffix(".bin")])
        info = read(inputs[0])
        info["stock"] = read(stock_output)
        write(output, union(info, stock_output, library, deadline, lambda value: write(output, value),
                            membership=output.with_suffix(".members")))
    elif mode == "probe-pair":
        from pr1688_search import search_pair

        stream = output.with_suffix(".bin")
        restrict_worker(allowed + [stream])
        case = read(inputs[0])
        distinct = {}
        row = search_pair(case["packet"], case["key"], case["fixed"], case["pair"],
                          library, deadline, distinct, case["cap"], stream)
        from hashlib import sha256
        target = bytes.fromhex(case["target"])
        found = any(sha256(b"".join(reading)).digest() == target for reading in distinct)
        if not found and stream.is_file():
            key_size = 2*case["packet"]["n"]
            record_size = key_size + sum(map(len, case["packet"]["crib"]))
            with stream.open("rb") as handle:
                for block in iter(lambda: handle.read(record_size), b""):
                    if sha256(block[key_size:]).digest() == target:
                        found = True
                        break
        write(output, row | dict(target_found=True if found else False if row["status"] == "COMPLETE" else None))
    elif mode in ("backbone", "one"):
        from pr1688_one import run

        allowed.extend([WORK / "tmp/reopen.dylib", output.with_suffix(".one"),
                        output.with_suffix(".counts"), output.with_suffix(".hits")])
        if mode == "one":
            allowed.extend(output.with_name(f"{output.stem}-row{i}").with_suffix(ext)
                           for i in range(27) for ext in (".hits", ".counts"))
        restrict_worker(allowed)
        run(mode, Path(inputs[0]), output, deadline)
    elif mode == "tiny-pair":
        from pr1688_checks import tiny

        restrict_worker(allowed + [library.with_name("tiny-pair.bin")])
        write(output, tiny(library, deadline))
    else:
        from pr1688_diagnose import diagnose

        write(output, diagnose(deadline))


if __name__ == "__main__":
    main()
