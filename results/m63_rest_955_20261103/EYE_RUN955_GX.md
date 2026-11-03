# Step955 GX single Eye runs and custody snapshot

{
  "before_eye_access": true,
  "cache_path": "results/c1k1_eye_run_20261102/generated/EYE_INPUT.json",
  "equivalence_sha256": "c9f9b874fe5aafa76ca8b880c3c422b641bdbccfd77dc0cd90d542f71f658782",
  "files": {
    "scripts/m63r955_common.py": "956aa9fd47610a2a3961fe06d1f51ffa4e36efbf5a72bba81662e019eb1447ca",
    "scripts/m63r955_eye.py": "96556ac666839076dce6f77b62a3bf7aec58105f6792c0bee1d44586494917ba",
    "scripts/m63r955_gxindependent.py": "76c3d59820cb5dd3be11fbc60b74363b81c368bb51c5fb86fa09e886587f0913",
    "scripts/m63r955_gxmodels.py": "c51982ab5e6d7047d5e50c61713532e4a2ba0a3d6cc6b023d4113f57cfa32eed",
    "scripts/m63r955_gxnative.cpp": "2fab68bb719be36bf81aa5d588901314895b048bb6df13c5d68f45eff3cd8c65",
    "scripts/m63r955_gxsearch.py": "070037d68c104b1afe3fc3b6315db039b64794c257469a7cd3be5acbcf552fcc",
    "scripts/m63r955_gxsource.py": "f235b1f3cfa41c2556de44e970e890e3d39b5179c6df3353d3fd9dde26f1e0fd",
    "scripts/m63r955_independent.py": "3529d55e3bb3cf21d3f4ca72dee5be7398fd0bd7f8ac18624eb1f39d372024dd",
    "scripts/m63r955_models.py": "3f81ba267a7fe7d21980d94aa5650a0c6c940e15692f1ec4630cc929dde035c0",
    "scripts/m63r955_native.cpp": "f7af4f57e84384608a5502cc2f840afe64ee8a0701e6efab9a9c82304bb85759",
    "scripts/m63r955_null_detect.cpp": "3a7c2c62dc7c626ec26f8af905704779dce389f84d1723d6218f81800a4d2084",
    "scripts/m63r955_null_kernel.cpp": "8c839fda1df45b95fcb9128424f4b3a4e7b047c21d52cbc9b016c4731776a356",
    "scripts/m63r955_nulls.py": "7b359334712bf4c8ee400f774bc15ea3dc92cfea4880fe1ca21ea10a74b59857",
    "scripts/m63r955_readability.py": "47c3af3ed43966292f0862ec53fa5544e2fa32ee3be71bb582c98ed24673ac7a",
    "scripts/m63r955_search.py": "110d4162b34c8d7c1e2f3416a61dffa618c5cfe192357646c6bc8ca5d443f6e7",
    "scripts/m63r955_source.py": "477daf99d84f525b7ac14d36e8fb85155108d717e2d921e052f83878822fdc13",
    "scripts/m63r955_verify.py": "29564212b1f53c2ca124db7581de6620a20560203941bee5caad568582a1c185",
    "scripts/m63r955_snapshot.py": "b7139fe84ecb0cd8a415278ef3a0bad41d36823e7653af78b55b3bb06a3013f9"
  },
  "framed_packet_sha256": "92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f",
  "gate_recounts_sha256": "00ee5ada274a13bbce8b73d114c8b945a3aab3e0a16d1e5da1bf03db5ebb9091",
  "gate_results_sha256": "fefc90dd039be3a9f3246b435dafa3ca44a9793d4bcfe12630ad28596a603ab0",
  "group": "GX",
  "models": [
    "GXH",
    "GXV",
    "GXW",
    "GXR"
  ],
  "nulls": "Unchanged953 Eye-parent null builder; four distinct fixed seeds per model, all built and independently certified before any model search; no reroll.",
  "prior_information": "All nine inputs previously exposed. Known83 labels, no doubles,36 opening forks,18 copied spans informed proposal design. No held-out-body or family-level claim.",
  "raw_access": "Reuse authenticated933 cache only. Missing packet is a genuine external blocker; do not open raw source here.",
  "rows": [
    {
      "model": "GXH",
      "null_seeds": [
        955950000,
        955950001,
        955950002,
        955950003
      ]
    },
    {
      "model": "GXV",
      "null_seeds": [
        955950004,
        955950005,
        955950006,
        955950007
      ]
    },
    {
      "model": "GXW",
      "null_seeds": [
        955950008,
        955950009,
        955950010,
        955950011
      ]
    },
    {
      "model": "GXR",
      "null_seeds": [
        955950012,
        955950013,
        955950014,
        955950015
      ]
    }
  ],
  "solver": "Same frozen gate settings, full finite key domain, canonical syntax, fixed A27v3.120s production+120s independent recount per call; zero legal keys in all4 certified nulls required before single Eye run.",
  "stop": "Any legal Eye key is EYE_CANDIDATE, quote full decryptions and stop new work. Otherwise exhaustive0 legal is EYE_EMPTY.",
  "utc": "2026-11-03T02:07:13.214644+00:00",
  "post_run_manifest_phase": {
    "stage": "3e",
    "script": "scripts/m63r955_snapshot.py",
    "scope": "After the one-shot GX Eye runs, hash only owned generated files into the bulk custody manifest. This remains within Stage3e, before Stage4; no additional model search, raw source read, parameter change or interpretation. Stage4 reuses the compact manifest without reopening Eye arrays."
  }
}

This exact freeze and every pinned source must be committed and pushed before any Stage3e Eye access.
