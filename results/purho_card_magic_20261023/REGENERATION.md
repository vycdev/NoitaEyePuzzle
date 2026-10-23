# Regeneration record

This is an exclusive-create historical run. Do not rerun it into the retained
output directory. A future reproduction needs a fresh task-owned output copy
and any new owner/orchestrator authorization required by AGENTS.md. Preserve
the historical scripts, receipts, source captures and failed C++11 compile.

Runtime: Python 3.12.10 standard library; Node for the required research-map
test; clang 21.1.8 with the installed MSVC headers/libraries for the original
MemoBinTester check. The cipher adapter executes only the named pure AST
definitions pinned in PROTOCOL.json from the existing XGAK and Solitaire scripts.
No third-party language model, search solver or unknown-key optimizer is used.

Source inputs are exactly SOURCE_URLS.json plus ADDITIONAL_SOURCE_URLS.json,
QR_SOURCE_AUDIT.json and COMMUNITY_ATTACHMENT_URLS.json. Their raw URLs are
`https://raw.githubusercontent.com/{owner}/{repo}/{commit}/{path}` using the
commit embedded in each recorded blob URL. Verify the recorded Git blob ID as
SHA1 of `blob {byte_count}\0` followed by the original bytes, plus each recorded
SHA256. Save source bodies only under the ignored `generated/public/` or
`generated/community/` paths recorded in MANIFEST.json. The repository field
notes attachment is UTF-16: do not silently replace its bytes with decoded
UTF-8 text. ATTACHMENT_CAPTURE_AUDIT.json preserves the actual correction.

The community search reads the 96 exact thread files enumerated in the earlier
`results/card_trick_key_sweep_20261023/COMMUNITY_SEARCH.json`; their recorded
URLs and hashes supply a fresh cache if needed. It does not search arbitrary
scratch, results, raw or truth folders. Full-profile controls read only the
named earlier `results/divergence_text_hunt_20261023/PROFILES.json` receipt.

Original command sequence, after source capture:

```powershell
python -X utf8 scripts/purho_card_sources.py
python -X utf8 scripts/purho_card_magic.py prepare
python -X utf8 scripts/purho_card_magic.py run
python -X utf8 scripts/purho_card_verify.py
python -X utf8 scripts/purho_card_profiles.py
python -X utf8 scripts/purho_card_closeout.py
python -X utf8 scripts/purho_card_sources.py qr
python -X utf8 scripts/purho_card_magic.py manifest
python scripts/build_research_map.py
node tests/test_research_map.cjs
git diff --check
python scripts/check_artifact_budget.py
```

The historical C++11 attempt in `purho_card_verify.py` fails on the installed
modern standard headers. The C++17 retry in `purho_card_closeout.py` succeeds
without changing the upstream source. Its three separate working directories
copy each declared data file to the helper's literal `mnemonica.txt` filename;
the captured originals are never overwritten.

Before any actual input opens, `prepare` must finish all 23,520 round trips and
the structural controls. The exact all-nine input path/hash is in PROTOCOL.json.
The original cap was 2026-10-23 18:53:50 UTC; an expired cap is not permission to
extend the run. Redirect OUT/GEN and declare a new authorized cap only in the
fresh reproduction copy, then repeat its declaration and controls. Do not claim
fresh blinding or gate credit for these previously exposed inputs.

The output-reading step is manual. Read every full selected string in
`generated/READING.txt`, preserving UNKNOWN runs and class halts, before writing
an INSPECTION.json receipt. Do not reuse this run's human verdict for a changed
output. All complete valid strings are selected automatically; this run had
none. The supplemental full-profile examples are constructed synthetic text
against an already known binary mask, after the literal run, and are not a
pretrial prediction or recovered plaintext.

The final support check records 83 labels for each of the three declared
frames, using only the named canonical input. It does not run another cipher
trial. MEMO_PROVENANCE.json and BRANCH_SURVEY.json retain the public metadata
checks; WEB_SOURCES.json records readable and unavailable web sources.
