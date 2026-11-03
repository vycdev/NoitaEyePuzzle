# Marathon63 V1 owner gate

{
  "kind": "GATE",
  "models": [
    "D1",
    "G1",
    "V1",
    "G2",
    "D2"
  ],
  "books": [
    1220,
    155,
    1720,
    1880
  ],
  "source_seed": 953200000,
  "key_seed": 953210000,
  "null_seed": 953220000,
  "seed_rule": "base+100*IDS.index(model)+case_index",
  "files": {
    "scripts/m63_build.py": "efb84ca8db5ab69bc6b270d616445458872aa04483a60c312ade4c4830cf4a78",
    "scripts/m63_campaign.py": "b62ea0f9eda778f0d7063f26c0531bacead78a2925ac215a65773df38e370b7e",
    "scripts/m63_common.py": "52d851a9ed8b075a013635dd67668d90cc9413ed018ebd49053927eb63557b41",
    "scripts/m63_eye.py": "5659eccbace75303ca0a4aa54a59301c37ff3bcd21e167cae9cf6f0f504c0bb8",
    "scripts/m63_hardfacts.py": "aefcc213a259e18fed9e03b1e5ff746719c4f145ad5744475a754a22e1f6bf9a",
    "scripts/m63_independent.py": "4adfd8dd91638ede7a5fc31ff2bc4b6a9d1f4ebbdf0adc8645a79e87f3ef8775",
    "scripts/m63_models.py": "76df2cb00aafff163944f2d53311ab522d731908d5359b6b43cc073e838c2833",
    "scripts/m63_native.cpp": "f7af4f57e84384608a5502cc2f840afe64ee8a0701e6efab9a9c82304bb85759",
    "scripts/m63_null_detect.cpp": "3a7c2c62dc7c626ec26f8af905704779dce389f84d1723d6218f81800a4d2084",
    "scripts/m63_null_kernel.cpp": "8c839fda1df45b95fcb9128424f4b3a4e7b047c21d52cbc9b016c4731776a356",
    "scripts/m63_nulls.py": "53a5ec06a841123652acac3049244ac4f31eb6bab7867ab269f7d5c19cfd56d5",
    "scripts/m63_readability.py": "915a343e9e353eed4da45ccf455ce8a9260a6b41c2bd8e4de8f3e146c7afbe91",
    "scripts/m63_search.py": "9f6463461db03513f81b711247ce173f35570b15c904e97201f6ee0ee7ccb86f",
    "scripts/m63_setup.py": "421d77d41fe5350e09ef1150589693a40c8583acb1ad084ad648af4810bee21e",
    "scripts/m63_source.py": "8180cf782453dc7080ac424118d2ee31817c1301e998b5ff44aafd8587e762e3"
  },
  "binary_sha256": "6906bc403d711af59356436025fc9dc7f7ae862816aa5436f191083c685fb66d",
  "null_binary_sha256": "d325865e8059494c27264bf99e1f24f46b6d9d17ebd07bb0c999879d05d532bc",
  "framing": "933 physical lengths, drop rawc0 only atStage5. Synthetic physical unit windows preserve36 exact forks and18 shifted34-unit pairwise copies; no book/key/map coordinates supplied to solver.",
  "domain": {
    "D1": 558092,
    "G1": 850750,
    "V1": 6806,
    "G2": 170150,
    "D2": 558092
  },
  "solver": "All legal nominal(m,q,g), no crib or language pruning; canonical source parse; unchanged A27v3 after normalized decoded text, descending fixed4gram then numeric-key tie. No source lookup.",
  "budget": "120s per complete production census;120s per independent whole-domain recount;2000 legal keys maximum, a cap fails. One serial numerical worker,130 charged machine minutes,3.5awake hours.",
  "nulls": "Copied945904/759 detector and kernel; fixed prefix/fork values, histograms, no doubles, all detected parent isomorphs and borders, plus all18 planted synthetic copy pairs. No replacement or reroll on failure.",
  "success": "PILOT2/2;GATE>=3/4 plants at>=98% positional plaintext accuracy, every residual certified by independent legal re-encryption of planted and selected texts to identical ciphertext. Unique plaintext classes require exact. Zero readable/admitted nulls, zero caps, exact all-key independent recount on every call. Pilot discrimination additionally requires each null per-body legal prefix depth strictly below its parent full length.",
  "equivalence": "Certify the whole selected alternative with one complete legal key, not separate per-character repairs. Exact key need not match. First-symbol naming ambiguity is paid and may be nontrivial.",
  "source_scope": "Each body concatenates literal normalized natural-prose windows with artificial seams. Variable-unit plaintext lengths differ from physical ciphertext lengths. PN scored by frozen A27v3 after ordinary normalization; no new scorer calibration claimed.",
  "utc": "2026-11-03T01:14:43.426889+00:00",
  "before_generation": true
}

The98% plus proven-equivalence owner rule is unchanged. Only a pass may authorize one Stage5 Eye run, after its freeze is committed and pushed.
