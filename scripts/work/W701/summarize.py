"""W701 summary: null comparison for the width margin, trimmed literal renderings."""
import json
import re
from collections import Counter

eye = json.load(open("eye_counts.json"))
res = {r["setting"]: r for r in eye["results"]}
out = {"eye": eye["summary"], "opening": eye["opening"]}

# null comparison: per deck, the menu-minimum W and per-setting W_min
for b in ("D9", "D"):
    null = json.load(open(f"null_{b}.json"))
    eye_w = {k.split("/", 1)[1]: v["W_min"] for k, v in res.items() if k.startswith(b + "/")}
    eye_menu_min = min(eye_w.values())
    null_menu = [min(w for w in r["W_min"].values() if w is not None) for r in null]
    le = sum(w <= eye_menu_min for w in null_menu)
    per_setting_le = []
    for name, w in eye_w.items():
        vals = [r["W_min"][name] for r in null if r["W_min"][name] is not None]
        per_setting_le.append((sum(v <= w for v in vals) + 1) / (len(vals) + 1))
    out[f"null_{b}"] = {
        "controls": len(null),
        "eye_menu_min_W": eye_menu_min,
        "null_menu_min_W_distribution": dict(sorted(Counter(null_menu).items())),
        "lower_tail_p_menu_min (inclusive plus one)": (le + 1) / (len(null) + 1),
        "null_nonzero_cells_total": {A: sum(r["nonzero"][A] for r in null) for A in ("27", "30", "37")},
        "per_setting_lower_tail_p_min": min(per_setting_le),
        "controls_with_F3_top_read_fail": sum(any(w is None for w in r["W_min"].values()) for r in null),
    }

# offsets
try:
    off = json.load(open("offsets.json"))
    out["offsets"] = {"W_any_min_overall": off["W_any_min_overall"], "validations": off["validations"],
                      "per_setting_min": {k: [v["W_any_min"], v["L"], v["offset"]]
                                          for k, v in off["settings"].items()}}
except FileNotFoundError:
    pass

# literal: trimmed renders and longest in-alphabet runs anywhere
blocks, runs = [], []
name, cur = None, []
for line in open("literal_render.txt", encoding="utf-8"):
    line = line.rstrip("\n")
    if line.startswith("## "):
        if cur:
            blocks.append(cur)
        cur = [line]
        name = line[3:].split(" legal")[0]
        continue
    cur.append(line)
    panel, txt = line.split(": ", 1)
    for m in re.finditer(r"[^·]+", txt):
        runs.append((len(m.group()), name, panel, m.group(), m.start()))
if cur:
    blocks.append(cur)
runs.sort(key=lambda r: (-r[0], r[1], r[2]))
with open("literal_top.txt", "w", encoding="utf-8") as f:
    f.write("# W701 literal primers: 24 longest-prefix settings in full ('·' = rank outside the alphabet)\n")
    for blk in blocks[:24]:
        f.write("\n".join(blk) + "\n")
    f.write("\n# 60 longest in-alphabet runs anywhere in the 15,552 literal panels (length, setting, panel, text, start)\n")
    for r in runs[:60]:
        f.write(f"{r[0]}\t{r[1]}\t{r[2]}\t{r[3]}\t{r[4]}\n")
out["literal_longest_run_anywhere"] = runs[0][0]
out["literal_run_histogram"] = dict(sorted(Counter(r[0] for r in runs).items()))
json.dump(out, open("summary.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps({k: v for k, v in out.items() if k not in ("opening",)}, indent=1, ensure_ascii=False)[:6000])
