"""Limited source-derived Noita coordinate RNG port; not an Eye decoder.

Upstream: vitaminmoo/noita-tools, revision
5fc3513393dea45efabf33e57b1a61d03e6a02b8, crates/noita-rng/{src/rng.rs,
src/batch.rs,tests/game_accuracy.rs}. Published vectors are provider testimony;
this script has not been compared directly with any Noita executable.

Supports u32 world seeds, integer coordinates in [-1000000,1000000], and
ordinary inclusive integer draws with -100000 <= lo <= hi <= 100000.
No fractional coordinates, float draws, distributions, wrapped/inverted ranges,
SetRandomFromWorldSeed or NG-count conversion. Caller supplies seed+NG count.

Source-derived portions Copyright (c) 2026 Graham Forest.
Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:
The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.
THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""

import argparse
import hashlib
import json
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path

MASK = 0xffffffff
M = 2147483647
SCALE = 4.656612875e-10
DIDDLE = (0, 4, 6, 25, 12, 39, 52, 9, 21, 64, 78, 92, 104, 118, 18, 32, 44) + (0,) * 15
BASE = Path(__file__).resolve().parents[1]
OUT = BASE / "results/native_rng_source_20261016"


def u32(value):
    if type(value) is not int or not 0 <= value <= MASK:
        raise ValueError("requires an unsigned 32-bit integer")
    return value


def step(state):
    residue = u32(state) * 16807 % M
    return residue if residue else M


def mix(a, b, c):
    a = ((a - b - c) & MASK) ^ (c >> 13)
    b = ((b - a - c) & MASK) ^ ((a << 8) & MASK)
    c = ((c - a - b) & MASK) ^ (b >> 13)
    a = ((a - b - c) & MASK) ^ (c >> 12)
    b = ((b - a - c) & MASK) ^ ((a << 16) & MASK)
    c = ((c - a - b) & MASK) ^ (b >> 5)
    a = ((a - b - c) & MASK) ^ (c >> 3)
    b = ((b - a - c) & MASK) ^ ((a << 10) & MASK)
    return ((c - a - b) & MASK) ^ (b >> 15)


def seed_map(g):
    u32(g)
    t = (g + (g < 0x80000000) + (g == 0)) & MASK
    index, remainder = divmod(g, 252645135)
    t = (t - index) & MASK
    t = (t + ((remainder < DIDDLE[index]) and
              (((g - 0xc3c3c3c7) & MASK) >= 58))) & MASK
    t = (t + (g > 0x80000000)) & MASK
    return (t >> 1) + (g == MASK)


def seed_state(world_seed, x, y):
    u32(world_seed)
    if any(type(v) is not int or not -1000000 <= v <= 1000000 for v in (x, y)):
        raise ValueError("only integer coordinates within +/-1000000 supported")
    salt = world_seed ^ 0x93262e6f
    ax, ay = x + (salt & 0xfff), y + ((salt >> 12) & 0xfff)
    e = int(float(ax) * 134217727.0) & MASK
    if abs(ay) < 102400 and abs(ax) > 1:
        product = (float(ay) * 3483.328 + float(e)) * float(ay)
    else:
        product = float(ay) * 134217727.0
    f = int(product) & MASK
    state = seed_map(mix(e, f, world_seed))
    for _ in range(1 + (world_seed & 3)):
        state = step(state)
    return state


class NativeRng:
    def __init__(self, world_seed, x, y):
        self.state = seed_state(world_seed, x, y)

    def draw(self, lo, hi):
        if (type(lo) is not int or type(hi) is not int or
                not -100000 <= lo <= hi <= 100000):
            raise ValueError("only ordinary inclusive ranges within +/-100000 supported")
        self.state = step(self.state)  # singleton ranges also consume one step
        return lo - int((hi - lo + 1) * (float(self.state) * -SCALE))


def digest(path):
    data = path.read_bytes()
    return {"path": path.relative_to(BASE).as_posix(), "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest()}


def validate():
    index = json.loads((OUT / "UPSTREAM_INDEX.json").read_text(encoding="utf-8"))
    files = []
    for item in index["files"]:
        path = BASE / item["path"]
        data = path.read_bytes()
        git_sha = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
        if git_sha != item["git_blob_sha1"]:
            raise RuntimeError("source bytes differ from upstream: " + item["path"])
        files.append({**item, **digest(path)})
    pairs = ((1, 100), (1, 1000), (0, 100000), (0, 1000))
    rows = [(123456789, x, y, expected) for x, y, expected in (
        (0, 0, [53, 965, 14867, 765]),
        (1, 1, [25, 288, 17432, 805]),
        (1000, 500, [3, 120, 60284, 983]),
        (1045, -1623, [85, 611, 1250, 140]),
        (-250, -3000, [60, 973, 96261, 464]),
        (7680, 14336, [34, 312, 66120, 769]))]
    rows += [(1, x, y, expected) for x, y, expected in (
        (5000, 1000, [82, 314, 40756, 884]),
        (-3694, 1000, [4, 761, 78373, 19]),
        (5000, -610, [31, 523, 86315, 904]),
        (-3694, -610, [24, 235, 82722, 952]))]
    checks = []
    for ws, x, y, expected in rows:
        rng = NativeRng(ws, x, y)
        got = [rng.draw(*pair) for pair in pairs]
        checks.append({"kind": "published_draws", "ws": ws, "x": x, "y": y,
                       "expected": expected, "got": got, "pass": got == expected})
    for ws, x, y, expected in (
        (1, 0, 0, 275022572), (1, 100, 100, 234958562),
        (12345, 42, -7, 1174086813), (987654321, 1000, -1000, 1918711439),
        (1, 159, 4, 2028909396), (1, 7680, 14336, 225594700),
        (123456789, 0, 0, 487650050), (123456789, 7680, 14336, 526979861)):
        got = seed_state(ws, x, y)
        checks.append({"kind": "published_state", "ws": ws, "x": x, "y": y,
                       "expected": expected, "got": got, "pass": got == expected})
    for state, expected in ((0, M), (2147483646, 2147466840), (M, M),
                            (2147483648, 16807), (4294967294, M), (MASK, 16807)):
        got = step(state)
        checks.append({"kind": "published_raw_step", "state": state,
                       "expected": expected, "got": got, "pass": got == expected})
    for state in (0, M, 4294967294):
        rng = NativeRng(1, 0, 0)
        rng.state = state
        got = [rng.draw(*pair) for pair in ((1, 100), (0, 100000), (1, 1000))]
        checks.append({"kind": "published_fixed_point", "state": state,
                       "expected": [100, 100000, 1000], "got": got,
                       "pass": got == [100, 100000, 1000]})
    # Local algebra/boundary checks, not additional engine ground truth.
    boundary = {0, 1, MASK, M, M + 1, 0xc3c3c3c7, 0xc3c3c3c7 + 57,
                0xc3c3c3c7 + 58}
    for idx, threshold in enumerate(DIDDLE):
        for delta in (-1, 0, 1):
            for v in (idx * 252645135 + delta, idx * 252645135 + threshold + delta):
                if 0 <= v <= MASK:
                    boundary.add(v)
    algebra = []
    for g in sorted(boundary):
        s = seed_map(g)
        assert 1 <= s <= M - 1
        for k in range(1, 5):
            serial = s
            for _ in range(k):
                serial = step(serial)
            assert serial == s * pow(16807, k, M) % M
            algebra.append((g, k))
    singleton = NativeRng(1, 0, 0)
    before = singleton.state
    assert singleton.draw(7, 7) == 7 and singleton.state == step(before)
    rejected = 0
    for fn, args in ((seed_state, (1, 0.5, 0)), (seed_state, (-1, 0, 0)),
                     (seed_state, (1, 1000001, 0)), (NativeRng(1, 0, 0).draw, (2, 1))):
        try:
            fn(*args)
        except ValueError:
            rejected += 1
        else:
            raise AssertionError("unsupported input accepted")
    ok = all(row["pass"] for row in checks)
    receipt = {
        "status": "PASS_PUBLISHED_VECTORS" if ok else "FAIL_PUBLISHED_VECTORS",
        "utc": datetime.now(timezone.utc).isoformat(), "python": sys.version,
        "platform": platform.platform(), "source": digest(Path(__file__)),
        "published_vector_groups": len(checks), "published_draw_values": 49,
        "published_seed_states": 8, "published_raw_steps": 6,
        "checks": checks, "local_tail_algebra_checks": len(algebra),
        "local_singleton_check": True, "unsupported_cases_rejected": rejected,
        "Eye_inputs_opened": 0, "Eye_cipher_trials": 0,
        "live_game_checked": False, "October_2020_checked": False,
        "exhaustive_seed_map_checked": False,
        "interpretation": "Source-derived capability only; no Eye signal or cipher-key mapping.",
    }
    OUT.mkdir(parents=True, exist_ok=True)
    def save(name, obj):
        (OUT / name).write_text(json.dumps(obj, indent=2) + "\n", encoding="utf-8", newline="\n")
    save("CONTROL.json", receipt)
    save("MANIFEST.json", {"revision": index["revision"], "files": files,
                           "port": digest(Path(__file__)),
                           "regenerate": "python scripts/noita_native_rng.py --validate",
                           "bulk_source_rule": "Fetch exactly UPSTREAM_INDEX paths at pinned revision as raw UTF8; check Git blob SHA1 before validation."})
    print(json.dumps({k: receipt[k] for k in ("status", "published_vector_groups",
          "published_draw_values", "published_seed_states", "published_raw_steps",
          "local_tail_algebra_checks", "Eye_cipher_trials")}))
    if not ok:
        raise SystemExit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--validate", action="store_true", required=True)
    parser.parse_args()
    validate()
