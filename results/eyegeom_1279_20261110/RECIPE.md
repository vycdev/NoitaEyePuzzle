# EYEGEOM1279 frozen practice recipe

This is a copies-only practice generator, not a recovery-gate pass or an Eye decoder. Use one selected repaired S3 source hypothesis. Its nominal source geometry is exact; its observed repeat census is variable. Do not supply the planted branch, plaintext, edits, seed, or key to a solver.

Frozen entry point: `scripts/eg1279_generator.py` SHA-256 `9b5a3648882cd364e8f3a9594af16e7a8a1cbbe466c51eff652ca68a1766c4d1`. The complete dependency SHA-256 list is in [PROTOCOL.json](PROTOCOL.json); verify every `code_pins` entry and `EYE_GEOMETRY.json` against that protocol. `eg1279_priors.py` contains pure predecessor definitions, and the task-owned native detector is `eg1279_detect.cpp`. `eg1279_model.py`/`eg1279_oracle.cpp` implement the measured necessary edit minimum; they are not a key solver.

## Fresh gate cases for lanes1–2

1. Before sampling, freeze the solver, model/framing, law (normally L1249), P or T(q=3/4), budget, inputs, matched null construction, readable-null criterion, and owner success rule. Preserve the standing98% plus proven-equivalence rule: at least3/4 fresh plants reach98%; every remaining difference is certified ciphertext-equivalent under a legal key, the key re-encrypts every message exactly, and matched nulls produce no readable text. A model with unique plaintext needs exact recovery. This practice run grants no Eye-run permission.
2. Reserve at least two NEW public narrative works per language, before plants. Audit the latest committed source/reservation metadata by provider ID, normalized title, linked PG/Runeberg aliases and WS ID. Do not reuse this step's four works, the dev set, or any earlier gate/source books. Save raw and prose-body captures only under the local clone's ignored generated directory, and commit hashes/URLs in a new source manifest. The `SOURCES.json` schema needs `books:[{language:"en"|"fi",id,title,body:{path,bytes,sha256},...}]`. Paths are relative to the repository; the body hash is enforced. English/Finnish both use A27 accent-folded a–z plus space, exactly as1274. No author/translation independence is implied by the alias audit.
3. Choose never-used source seeds, disjoint from main `1279000000000..1279110000019`, checks `1279100000000..1279100000009`, and dev `1279200000000..1279200000003`. Alternate book index0/1. Independently freeze those seeds before producing any plants. The generator derives the law-specific key seed deterministically; do not tune or reject plants to match Eye statistics.
4. Compile the frozen detector, with TMPDIR and CLANG_MODULE_CACHE_PATH inside `generated/eg1279/`, using `clang++ -O3 -std=c++17 -dynamiclib scripts/eg1279_detect.cpp -o generated/eg1279/detect.dylib`. Then invoke the single generator entry point:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/eg1279_generator.py \
  --seed 1280000000000 --language en --law L1249 --model T --book-index 0 \
  --sources generated/eg1279/fresh_sources.json \
  --solver-out "$PWD/generated/eg1279/fresh_case1.json" \
  --answer-out "$PWD/generated/eg1279/answers/fresh_case1.json"
```

The shown seed is an example, not a reservation. Pass absolute output paths (as above) because the frozen CLI prints repository-relative hash receipts from absolute paths. The answer path must be inside this clone's `generated/eg1279/`. Freeze the four fresh cases and nulls in a separate gate manifest; seal solver outputs before revealing answers. Commit only answer SHA-256s. Never use the practice dev answers for gate scoring.

## Exact construction and solver exposure

One shared reset deck,83 random card names, readers3a, nine body lengths/order and prefix tree from `EYE_GEOMETRY.json`. P redraws independent prose at every child of every split. T retains the first child and independently changes later-child suffix letters with probability3/4, always to a different letter; fork letters are forced distinct. Project all full-copy equality components simultaneously from their lexicographically first prose cells, retain the fixed background, then change(6,70)/(7,83) to different letters. Every retained equality is checked, as is every nominal copy offset's edited/unedited status. No sequential overwrite, detector conditioning, planted-window resampling or key fit occurs. P/T describe pre-projection sources; this is artificial copied prose, not a natural full passage.

The exact1262 priors are L1249 (uniform even defect<=2 endpoints), W4/W8 (exact support4/8 derangements), T0 identity and common+1 rotation; C0nd uses free full moves. All laws enforce all729 no-double pairs. Card labels/reset are uniform and shared across messages. The generator physically re-encrypts and known-key decrypts its synthetic output; it never loads the Eyes.

Solver packets contain only ciphertext, public n/a/readers/body order, measured opening lengths and core751-detected windows. They contain zero crib letters, planted windows, edit cells or seeds. A detected isomorph is not authenticated as a plaintext copy. Do not automatically give copies-only solvers the generator's nominal branch. The four dev packets are EN×2/FI×2 under L1249/T. The [manifest](DEV_MANIFEST.json) SHA-256 is `19fd06b532038e4033415ea671c0165414f9a46d87daa54c9855ad4cec1877e7`; its four answer hashes are committed and answers remain ignored.

## Reproduce this measurement

Run `eg1279_setup.py` for compilation and prerequisite/geometry replay, then `eg1279_sources.py` for public source reservation, `eg1279_run.py freeze`, `eg1279_run.py main`, `eg1279_replay.py`, and `eg1279_finish.py`. A live source reservation may choose different works as the shared ledger grows; exact reproduction uses the captured book bodies matching committed hashes, regenerable from the recorded public URLs when unchanged. The setup recomputes the same geometry and Stage0 counts. Main uses20 plants per law/language/model, one process and single-thread native calls. Every UTC second is charged against the original2.5-hour cap in historical scripts; for a later independent reproduction, copy the runner and set a new start before freezing, without altering generator/law/statistics. No long job is requested.
