"""Audit deliverables and regenerate the W489 bulk file manifest."""
import hashlib
import json
from pathlib import Path
import platform
import numpy as np
import scipy
from calibrate import OUT, BULK, LABELS, SIZES, save


def load(name):
    return json.loads((OUT/(name+".json")).read_text())


def main():
    data = load("calibration")
    order = load("order")
    pairs = load("pairs")
    transfer = load("transfer")
    files = {}
    undefined = []
    cells = 0
    for tag in ("EN_split","EN_historical","FI_split","FI_historical"):
        meta = data[tag]
        for n in SIZES:
            for ext in ("tsv","est","idx"):
                path = BULK/f"{tag}_{n}.{ext}"
                blob = path.read_bytes()
                files[path.name] = dict(bytes=len(blob),sha256=hashlib.sha256(blob).hexdigest())
            trial = meta[str(n)]
            for kind in ("contig","iid"):
                for key in LABELS:
                    c = trial[kind][key]
                    cells += 1
                    if c["nonpositive"]:
                        undefined.append((tag,n,kind,key,c["nonpositive"]))
            assert max(abs(z) for z in pairs[tag][str(n)]["z"]) < 6
        for key in LABELS:
            assert pairs[tag]["1027"]["contiguous"][key]==order[tag]["all"][key]
        assert len(transfer[tag[:2]]["folds"])==50
    assert cells==96 and len(files)==36
    save("bulk_manifest",dict(files=files,python=platform.python_version(),numpy=np.__version__,
                              scipy=scipy.__version__,cells=cells,undefined=undefined))
    allowed = [OUT/(x+".json") for x in ("calibration","order","replay","known","pairs","disjoint",
                                          "transfer","bound","bulk_manifest")]
    allowed += [OUT/(x+"_"+mode+".tsv") for x in ("EN","FI") for mode in ("split","historical")]
    sizes = [p.stat().st_size for p in allowed]
    assert max(sizes)<2**20 and sum(sizes)<5*2**20
    print(cells,undefined,len(files),sum(f["bytes"] for f in files.values()),max(sizes),sum(sizes))


if __name__=="__main__":
    main()
