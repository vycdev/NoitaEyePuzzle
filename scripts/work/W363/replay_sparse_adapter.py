"""Supply explicit zero bins to the two frozen scalar replay readers."""

import sys

import decompose_replay
import decoy_replay
import packet_replay
from run import BULK, pin, read_json, unpack


LOCAL = BULK / "local"


MODES = {"decomposition": (decompose_replay, decompose_replay.replay),
         "packets": (packet_replay, packet_replay.verify_all),
         "decoys": (decoy_replay, decoy_replay.check)}


def training_tables(path):
    result = unpack(path)
    if path == BULK / "counts.json.gz":
        seal = read_json(BULK / "seal.json")
        assert pin(path) == seal["outputs"]["counts"]
        for cell, models in result.items():
            n = int(cell.rsplit("-",1)[1])
            for banks in models["repeat"]:
                for sparse, width in zip(banks,(6,2,5)):
                    present = {key for key, _ in sparse}
                    sparse.extend([key,0] for key in range(width) if key not in present)
            for bank, in models["distinct"]:
                present = {key for key, _ in bank}
                bank.extend([key,0] for key in range(1,n+1) if key not in present)
    elif path == LOCAL / "counts.json.gz":
        seal = read_json(LOCAL / "seal.json")
        assert pin(path) == seal["outputs"]["counts.json.gz"]
        for cell, models in result["baseline"].items():
            for banks in models["pooled"]:
                for sparse, width in zip(banks,(6,2,5)):
                    present = {key for key, _ in sparse}
                    sparse.extend([key,0] for key in range(width) if key not in present)
    return result


if __name__ == "__main__":
    module, execute = MODES[sys.argv[1]]
    module.unpack = training_tables
    execute()
