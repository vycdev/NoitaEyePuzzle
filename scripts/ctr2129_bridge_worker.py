"""Exercise raw letter names through the frozen formula on practice data only."""

import sys

from bv2128_protocol import LANE1
from bv2128_worker import main


def named_at_zero(case):
    # The ordinary worker asserts canonical names before doing exactly this
    # projection. Here the names are deliberately permuted for the bridge.
    assert set(case) == {"n", "width", "reader_count", "ciphertext", "pattern"}
    assert all(0 <= a < case["reader_count"] for row in case["pattern"] for a in row)
    return dict(n=case["n"], width=case["width"], reader_count=case["reader_count"],
                ciphertext=case["ciphertext"], prefixes=case["pattern"], space_site=0)


if __name__ == "__main__":
    sys.path.insert(0, str(LANE1 / "scripts"))
    import jl1966_cases

    jl1966_cases.at_zero = named_at_zero
    main()
