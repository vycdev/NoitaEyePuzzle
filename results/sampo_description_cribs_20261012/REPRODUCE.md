Python3 standard library only; no network or old-module execution. Use a fresh output folder:

python scripts/sampo_description_cribs.py --stage prepare --root . --out results/sampo_description_cribs_FRESH
python scripts/sampo_description_cribs.py --stage extract --root . --out results/sampo_description_cribs_FRESH
python scripts/sampo_description_cribs.py --stage verify --out results/sampo_description_cribs_FRESH

Prepare controls/source-selector verification precede any installed CSV read. Extract refuses a changed CSV pin and never opens canonical inputs. Verify checks only this owned package/source; it does not re-read source inputs or rerun extraction. Original bytes, selected fields and source snapshots are in ignored generated/ with raw manifest pins. Cases are exact declared whole-field transforms; placeholders/escapes remain literal. Current wording is unverified-October.
