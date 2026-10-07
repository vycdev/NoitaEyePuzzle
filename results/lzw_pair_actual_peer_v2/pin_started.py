import hashlib
import json
import re
from pathlib import Path

root = Path.cwd()
brief = (root / "scratch" / "luna_breadth_brief_v3.md").read_text(encoding="utf-8")
hits = re.findall(r"^SHA256:\s*([a-f0-9]{64})$", brief, flags=re.MULTILINE)
if len(hits) != 1:
    raise SystemExit(f"Expected exactly one literal brief SHA256 field; found {len(hits)}")
out = root / "results" / "lzw_pair_actual_peer_v2"
source = out / "screen.py"
menu = out / "MENU.json"
payload = {
    "protocol": "lzw_pair_actual_peer_v2",
    "status": "STARTED",
    "expected_input_sha256": hits[0],
    "input_path": "scratch/luna_first_eight_input_v1.json",
    "source": "screen.py",
    "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
    "menu": "MENU.json",
    "menu_sha256": hashlib.sha256(menu.read_bytes()).hexdigest(),
    "scope": {
        "bodies": ["east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4"],
        "lengths": [98, 102, 117, 101, 136, 123, 118, 119],
        "directions": ["forward", "reverse"],
        "output": "all repeated ordered adjacent pairs and all zero-based start positions",
        "assumptions": [
            "fixed injective visible-code labels",
            "each body a contiguous stream portion",
            "append a new phrase on every nonterminal greedy phrase output",
            "no full-table freeze or suppression",
            "no clear, reset, deletion, code reuse, or within-body relabeling"
        ],
        "input_reused": True,
        "statistical_holdout": False
    },
    "provenance": "v1 marker creation failed before input access; v1 files preserved unchanged",
}
with (out / "STARTED.json").open("x", encoding="utf-8", newline="\n") as f:
    json.dump(payload, f, indent=2, sort_keys=True)
    f.write("\n")
print(json.dumps({"expected_input_sha256": hits[0], "source_sha256": payload["source_sha256"], "menu_sha256": payload["menu_sha256"]}, sort_keys=True))
