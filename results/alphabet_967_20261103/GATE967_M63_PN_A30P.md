# Frozen owner gate M63_PN_A30P

{
  "cell": "M63_PN_A30P",
  "model": "PN",
  "alphabet": "A30P",
  "phase": "GATE",
  "books": [
    11666,
    558,
    599,
    573
  ],
  "source_seed": 967502400,
  "key_seed": 967512400,
  "null_seed": 967522400,
  "case_rule": "base+case",
  "files": {
    "scripts/alph967_campaign.py": "3e2f114ab5c7b5433aca4761184d1b1c3a8911df34668adcaba3b50a900bd3e0",
    "scripts/alph967_common.py": "b83269da9fa9d858008d71ffa2364b2102b1e27df5d7ae321bc1fcc4d4bb4448",
    "scripts/alph967_independent.py": "58f9721323169910a6d07c517515776b38a2cdc2326459065bde60d88a4c9687",
    "scripts/alph967_mismatch.py": "0f9866428df100312ab26b2a2c08975e804c2f999cc65a443c8211592381ba8b",
    "scripts/alph967_models.py": "82c8fd80d64d5cf97a7eb5ce3a050e26d168c41f296afa2cd5634d0f2cb2214d",
    "scripts/alph967_native.cpp": "a9296e2d82e377756de6200c835138678940f131ff2c0f6dfa9f81e58149d999",
    "scripts/alph967_null_detect.cpp": "3a7c2c62dc7c626ec26f8af905704779dce389f84d1723d6218f81800a4d2084",
    "scripts/alph967_null_kernel.cpp": "8c839fda1df45b95fcb9128424f4b3a4e7b047c21d52cbc9b016c4731776a356",
    "scripts/alph967_nullcheck.py": "c6c7c1b7533b0fbc01e86b0ecf1ba144c0c6ddca829e54e909e589b7f71b6b21",
    "scripts/alph967_nulls.py": "06b29e0816db95ad6786abcc1551e6a8b51f56f4878a36b720fb385ec46dc08b",
    "scripts/alph967_plan.py": "56245bb9b37ed497198a81be2ef215406612fe29567d02a028aa81f9e4a34cdd",
    "scripts/alph967_search.py": "1935a82c230715a9cf61c1debd10706a63e650babcf458e49b35b1f52f80f12a",
    "scripts/alph967_setup.py": "859e9e354e4eb220fd109a69d12f9f30782c9703066c8c19caf9fee3e7e1b4d5",
    "scripts/alph967_short.cpp": "14de3eb73c515f98cf7b56ef5b9433c45c9471222b4969af616e269b8c2b0641",
    "scripts/alph967_shortnative.py": "d00bc50b22e6bb273f7f8bd75497e14faa04bc6140b093501fb90e542bf4a7a2",
    "scripts/alph967_shortpilot.py": "adfc1571ef48469c09667cddc7bc369bb652e1dd29028b8b3b46ab788fead902",
    "scripts/alph967_shortref.py": "34848c99b827b994d4214bbd7955cef88c5ee83d0025bc0faca0680f9bcb5306",
    "scripts/alph967_source.py": "344f7fc25cd144062df36488715e0c8dc888b709f71d9726e491d94039ee2ec8"
  },
  "menu_sha256": "d5a2e5c969dabeca40467387aac5380fe517893ecdf5ddbaf89b2a19bfc47d15",
  "source_sha256": "15f14014639b99ef636352ea3d021ae5bf83d8972941d500ae1bbad8eeb7bce2",
  "binary_sha256": "3c2fbcbc0f03d30a9b06fe0682bfb0786bee15c564aacd26c3011cf83689b518",
  "null_binary_sha256": "556a6ea59cb1871c5b410999bbd0f1248484669983709156bbd9f9cde82000c3",
  "success": {
    "candidate_smallest": [
      "V1",
      "V2",
      "R1",
      "DG",
      "PN"
    ],
    "formula": "base+1000*alphabet_index+100*machine_index+case; fixed menu order V1,V2,R1,DG,PN",
    "gate": ">=3/4 qualify at >=98%, unique texts exact; all residuals certified via complete legal keys under exact reencryption; every null zero legal keys; tightness passes.",
    "gate_key_seed": 967510000,
    "gate_null_seed": 967520000,
    "gate_nulls": 4,
    "gate_plants": 4,
    "gate_source_seed": 967500000,
    "if_tolerant": "Only four cheapest distinct cells per alphabet. Cost pilot of all five smallest-domain M63 unit encoders, then rank by seconds with ID tie break. PN and no-space V2 are algebraic aliases: keep V2 and mark PN duplicate. No replacement after pilot/tightness failure.",
    "key_seed": 967310000,
    "null_seed": 967320000,
    "pilot": "2/2 qualify at >=98%, unique texts exact; every null zero legal keys; tightness passes.",
    "pilot_nulls": 2,
    "pilot_plants": 2,
    "sealing": "All phase outputs sealed before opening separate answer files. Procedural single-executor separation, not OS enforced.",
    "selection": "First legal numeric key, no language scoring. Exhaust whole paid key domain. 60 seconds/call and 10000-key capacity; incomplete never passes.",
    "source_seed": 967300000,
    "tightness": "All full legal texts must be identical or a declared local reset-offset equivalence: same multiplier/chart, same body lengths, only first two source characters may differ in each body, <=2% from selected; every full key reencryption exact. Otherwise LEGALITY_LOOSE stops the cell."
  },
  "before_generation": true,
  "utc": "2026-11-03T08:54:50.794716+00:00"
}

Outcome: **GATE_PASSES**. Correct counts [1018, 1018, 1018, 1018], null legal counts [0, 0, 0, 0]. All output seals precede answer grading.
