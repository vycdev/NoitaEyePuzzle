"""W759 cell construction shared by the runs."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import w759lib as K  # noqa: E402

_BANKS = {}


def bank(stop, draw, qor):
    key = (stop, draw, qor)
    if key not in _BANKS:
        _BANKS[key] = K.RowBank(stop, draw, qor)
    return _BANKS[key]


def cell_inputs(st, variant, wl, B):
    deck, sn, frame, draw, mk, qor, num, crule = st
    stop = K.STOPS[sn]
    A, totals = K.TOTALS[variant]
    Z = K.zs(B, wl, frame, stop, draw, mk)
    return Z, bank(stop, draw, qor).get, K.cinv(crule, A), A, totals, num


def run_cell(st, variant, wl, B, record=False, cap_cpu=1500.0, keep=200, preset=None):
    Z, getrow, Cinv, A, totals, num = cell_inputs(st, variant, wl, B)
    return K.search(Z, getrow, Cinv, A, totals, num, record=record, cap_cpu=cap_cpu, keep=keep, preset=preset)
