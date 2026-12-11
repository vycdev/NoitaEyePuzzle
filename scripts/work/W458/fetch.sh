#!/bin/sh
set -eu
cd generated/work_W458
get() {
  curl -fsSL --max-filesize 180000 --max-time 25 "$1" -o "$2"
}
base=https://tangled.org/cee.wtf/noita-research-lab/raw/main/ledger/contributions
for s in east-three-fifth-band-seams copied-paths-and-independent-directions vertical-order-of-the-printed-bands; do
  get "$base/$s/REPORT.md" "$s.md"
  get "$base/$s/research-notes.md" "$s-notes.md"
done
korean=https://raw.githubusercontent.com/Neontree0720/lumencrypt-research/1339bb57abf03f5ec88d58bdcc433aea6eac61e6/noita
for f in tri seq eyes; do
  get "$korean/data/$f.json" "$f.json"
done
for f in tri seq; do get "$korean/scripts/$f.py" "$f-source.txt"; done
get "$korean/scripts/grid.py" grid-source.txt
get "$korean/RESEARCH.md" korean.md
get 'https://raw.githubusercontent.com/wiki/Lymm37/eye-messages/Isomorphs-(Gap-Patterns).md' january.md
base=https://api.github.com/repos/ngraham20/NoitaCryptographyResearch
pin=901123781c8af9a164bd71bda082391933611162
get "$base/git/trees/$pin?recursive=1" tree.json
get "$base/commits?sha=$pin&path=eye/reference/noita_eye_data_trigrams.csv&per_page=10" history.json
for path in README.md python/message.py python/panel.py src/main.rs src/util.rs; do
  get "https://raw.githubusercontent.com/ngraham20/NoitaCryptographyResearch/$pin/eye/$path" "ng-$(basename "$path").txt"
done
