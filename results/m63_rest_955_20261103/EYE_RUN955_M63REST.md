# Step955 REST single Eye runs

{
  "group": "REST",
  "models": [
    "V2",
    "R1",
    "DG",
    "PN"
  ],
  "rows": [
    {
      "model": "V2",
      "null_seeds": [
        955900000,
        955900001,
        955900002,
        955900003
      ]
    },
    {
      "model": "R1",
      "null_seeds": [
        955900004,
        955900005,
        955900006,
        955900007
      ]
    },
    {
      "model": "DG",
      "null_seeds": [
        955900008,
        955900009,
        955900010,
        955900011
      ]
    },
    {
      "model": "PN",
      "null_seeds": [
        955900012,
        955900013,
        955900014,
        955900015
      ]
    }
  ],
  "files": {
    "scripts/m63r955_common.py": "956aa9fd47610a2a3961fe06d1f51ffa4e36efbf5a72bba81662e019eb1447ca",
    "scripts/m63r955_models.py": "3f81ba267a7fe7d21980d94aa5650a0c6c940e15692f1ec4630cc929dde035c0",
    "scripts/m63r955_source.py": "477daf99d84f525b7ac14d36e8fb85155108d717e2d921e052f83878822fdc13",
    "scripts/m63r955_search.py": "110d4162b34c8d7c1e2f3416a61dffa618c5cfe192357646c6bc8ca5d443f6e7",
    "scripts/m63r955_independent.py": "3529d55e3bb3cf21d3f4ca72dee5be7398fd0bd7f8ac18624eb1f39d372024dd",
    "scripts/m63r955_native.cpp": "f7af4f57e84384608a5502cc2f840afe64ee8a0701e6efab9a9c82304bb85759",
    "scripts/m63r955_nulls.py": "7b359334712bf4c8ee400f774bc15ea3dc92cfea4880fe1ca21ea10a74b59857",
    "scripts/m63r955_null_kernel.cpp": "8c839fda1df45b95fcb9128424f4b3a4e7b047c21d52cbc9b016c4731776a356",
    "scripts/m63r955_null_detect.cpp": "3a7c2c62dc7c626ec26f8af905704779dce389f84d1723d6218f81800a4d2084",
    "scripts/m63r955_readability.py": "47c3af3ed43966292f0862ec53fa5544e2fa32ee3be71bb582c98ed24673ac7a",
    "scripts/m63r955_verify.py": "29564212b1f53c2ca124db7581de6620a20560203941bee5caad568582a1c185",
    "scripts/m63r955_eye.py": "96556ac666839076dce6f77b62a3bf7aec58105f6792c0bee1d44586494917ba"
  },
  "gate_results_sha256": "c83d5fdf9da3096cb7ae78abcb62a896657ba2672423584ebd6b6181a3bd9d1d",
  "gate_recounts_sha256": "b7cf44d947d8a6962ec83909af57ab526f75786c50467eaa90bae9e20c884aaa",
  "equivalence_sha256": "2802a976a73643b7fcfdea7bc56c699c5a8759f86fbd466e1a378e1cc8429c6f",
  "cache_path": "results/c1k1_eye_run_20261102/generated/EYE_INPUT.json",
  "framed_packet_sha256": "92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f",
  "raw_access": "Reuse authenticated933 cache only. Missing packet is a genuine external blocker; do not open raw source here.",
  "solver": "Same frozen gate settings, full finite key domain, canonical syntax, fixed A27v3.120s production+120s independent recount per call; zero legal keys in all4 certified nulls required before single Eye run.",
  "nulls": "Unchanged953 Eye-parent null builder; four distinct fixed seeds per model, all built and independently certified before any model search; no reroll.",
  "prior_information": "All nine inputs previously exposed. Known83 labels, no doubles,36 opening forks,18 copied spans informed proposal design. No held-out-body or family-level claim.",
  "stop": "Any legal Eye key is EYE_CANDIDATE, quote full decryptions and stop new work. Otherwise exhaustive0 legal is EYE_EMPTY.",
  "utc": "2026-11-03T01:45:50.032582+00:00",
  "before_eye_access": true
}

This exact freeze and every pinned source must be committed and pushed before this stage may read the authenticated packet.
