"""Run the FRESHGATE960 ending search and C1 with an explicit file allowlist."""
import ctypes
from pathlib import Path
import sys

import lg1603_worker as frozen
from sm1645_prefix import restrict_worker


if __name__ == '__main__':
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    out, stop, packet, prior, assets, language = sys.argv[1:]
    output, packet, prior = map(Path, (out, packet, prior))
    frozen.c1.ASSETS = Path(assets)
    restrict_worker([packet, prior, output, output.with_suffix('.json.tmp'), Path(frozen.c1.GUARDS),
                     *map(Path, frozen.c1.paths(language))])
    frozen.search(packet, prior, output, float(stop), language)
