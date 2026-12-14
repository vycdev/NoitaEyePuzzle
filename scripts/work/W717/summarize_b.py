"""Compare numpy and C++ Menu B results and summarize."""
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import w717lib as w
from menu_b import CELLS

OUT = w.HERE / 'out'


def main():
    N = (OUT / 'dirs.bin').stat().st_size // 83
    a = np.frombuffer((OUT / 'menu_b_numpy_eyes.bin').read_bytes(), dtype=np.uint8).reshape(16, N, 8)
    b = np.frombuffer((OUT / 'cpp_eyes.bin').read_bytes(), dtype=np.uint8).reshape(16, N, 8)
    aff = np.frombuffer((OUT / 'dirs_affine.bin').read_bytes(), dtype=np.uint8).astype(bool)
    agree_width = bool((a[:, :, :4] == b[:, :, :4]).all())
    agree_lead = bool((a[:, :, 4] == b[:, :, 4]).all() and (a[:, :, 6] == b[:, :, 6]).all())
    kind = a[:, :, 0]
    res = dict(directories=N, affine_aliases=int(aff.sum()), programs=16 * N,
               engines_agree_width_kind_panel_c_count=agree_width,
               engines_agree_rejoin_leading_runs=agree_lead,
               survivors=int((kind == 0).sum()), top_faults=int((kind == 1).sum()),
               overflow_faults=int((kind == 2).sum()),
               survivors_non_affine=int((kind[:, ~aff] == 0).sum()))
    over = kind == 2
    res['overflow_panel'] = {w.NAMES[k]: int(v) for k, v in sorted(Counter(a[:, :, 1][over].tolist()).items())}
    cs = a[:, :, 2][over & (a[:, :, 1] == 0)]
    res['E1_overflow_c_min_max'] = [int(cs.min()), int(cs.max())] if cs.size else None
    res['latest_overflow'] = max(((int(p), int(c)) for p, c in set(zip(a[:, :, 1][over].tolist(), a[:, :, 2][over].tolist()))))
    res['per_cell'] = []
    for ci, cell in enumerate(CELLS):
        k = kind[ci]
        res['per_cell'].append(dict(cell='-'.join(map(str, cell)), survivors=int((k == 0).sum()),
                                    top=int((k == 1).sum()),
                                    E1_share=round(float((a[ci, :, 1] == 0).mean()), 4)))
    lead1, lead2 = a[:, :, 4], a[:, :, 6]
    valid = (lead1 != 255) & (lead2 != 255)
    res['rejoin_valid_programs'] = int(valid.sum())
    res['rejoin_lead_c29_dist'] = {int(k): int(v) for k, v in sorted(Counter(lead1[valid].tolist()).items())}
    res['rejoin_lead_c37_dist'] = {int(k): int(v) for k, v in sorted(Counter(lead2[valid].tolist()).items())}
    res['rejoin_all17'] = int(((lead1 == 4) & (lead2 == 13)).sum())
    res['tau_fixed_total_c37_max'] = int(a[:, :, 7][valid].max())
    res['rank_equal_total_c37_max_cpp'] = int(b[:, :, 7][valid].max())
    res['tau_fixed_total_c37_dist'] = {int(k): int(v) for k, v in sorted(Counter(a[:, :, 7][valid].tolist()).items())}
    res['rank_equal_total_c37_dist_cpp'] = {int(k): int(v) for k, v in sorted(Counter(b[:, :, 7][valid].tolist()).items())}
    (OUT / 'menu_b_summary.json').write_text(json.dumps(res, indent=1) + '\n')
    print(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
