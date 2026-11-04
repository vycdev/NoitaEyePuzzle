# Frozen step991 single Eye menu run per gated prior

{
  "step": 991,
  "build": {
    "adapter_source_byte_identical": true,
    "binary_sha256": "8c801c4058790d967ae44df7ec671fb1f29af8110c31a804fbcb8238439bc014",
    "tables": [
      {
        "bytes": 2241,
        "cells": 2241,
        "keywords": 1,
        "model": "M63_G1",
        "sha256": "53d19f4907860a7c5ce3b55119c0c4bd760d0f0bd49bdb79dde4bdb4c33f3f4f"
      },
      {
        "bytes": 907605,
        "cells": 907605,
        "keywords": 405,
        "model": "M61_A1",
        "sha256": "f425fd3ac6f01c0a0d269bd1b8cb520ba5dcb195d7db276d3d405fb6de7d9a08"
      },
      {
        "bytes": 1633689,
        "cells": 1633689,
        "keywords": 729,
        "model": "M61_A4",
        "sha256": "9df03d0cdd31a1a15722ddf5a24e7bd8c081f99ab08e05b29d424e6cf3ed7824"
      },
      {
        "bytes": 1633689,
        "cells": 1633689,
        "keywords": 729,
        "model": "M62_K1",
        "sha256": "ab6a5a9d84059bafd957b51f991ff924f50a8a0f4bc2e0849c5d5c7991eea18e"
      }
    ]
  },
  "priors": [
    {
      "model": "M61_A4",
      "action_keywords": 729,
      "action_domains": [
        [
          0,
          1,
          2,
          3,
          4,
          5,
          6,
          7,
          8,
          9,
          10,
          11,
          12,
          13,
          14,
          15,
          16,
          17,
          18,
          19,
          20,
          21,
          22,
          23,
          24,
          25,
          26
        ],
        [
          0,
          1,
          2,
          3,
          4,
          5,
          6,
          7,
          8,
          9,
          10,
          11,
          12,
          13,
          14,
          15,
          16,
          17,
          18,
          19,
          20,
          21,
          22,
          23,
          24,
          25,
          26
        ],
        [
          0
        ],
        [
          0
        ]
      ],
      "rung": "1_25X",
      "shape": [
        30,
        30,
        30,
        6,
        11,
        6,
        25,
        25,
        25
      ],
      "menu_real": 2000,
      "menu_decoy": 200,
      "menu_digest": "b38df0c667304c0bb20440e8f828a1ac765f3af67449b6a4c9ceb33976a0a67c",
      "decoy_digest": "cfb115ea5ec589516562b34521800493e9d40838d3fc7bef2e8f0700914c219a",
      "median_wrong_seconds": 0.04435495800134959,
      "p95_wrong_seconds": 0.04940099999657832,
      "p95_rule": "conservative nearest-rank empirical95percentile of16menu calls",
      "estimate_seconds": 0.0617512499957229,
      "gate_calls": 4008,
      "eye_calls": 4200,
      "gate_forecast_machine_seconds": 487.4990099828574,
      "positive_call_cap_reserve_seconds": 240,
      "eye_forecast_machine_seconds": 259.3552499820362,
      "price_caps": 0,
      "price_keys": 0
    },
    {
      "model": "M61_A1",
      "action_keywords": 405,
      "action_domains": [
        [
          0,
          1,
          2,
          3,
          4,
          5,
          6,
          7,
          8,
          9,
          10,
          11,
          12,
          13,
          14
        ],
        [
          0,
          1,
          2,
          3,
          4,
          5,
          6,
          7,
          8,
          9,
          10,
          11,
          12,
          13,
          14,
          15,
          16,
          17,
          18,
          19,
          20,
          21,
          22,
          23,
          24,
          25,
          26
        ],
        [
          0
        ],
        [
          0
        ]
      ],
      "rung": "1_25X",
      "shape": [
        30,
        30,
        30,
        6,
        11,
        6,
        25,
        25,
        25
      ],
      "menu_real": 2000,
      "menu_decoy": 200,
      "menu_digest": "b38df0c667304c0bb20440e8f828a1ac765f3af67449b6a4c9ceb33976a0a67c",
      "decoy_digest": "cfb115ea5ec589516562b34521800493e9d40838d3fc7bef2e8f0700914c219a",
      "median_wrong_seconds": 0.03831720850575948,
      "p95_wrong_seconds": 0.04275212500942871,
      "p95_rule": "conservative nearest-rank empirical95percentile of16menu calls",
      "estimate_seconds": 0.05344015626178589,
      "gate_calls": 4008,
      "eye_calls": 4200,
      "gate_forecast_machine_seconds": 454.18814629723784,
      "positive_call_cap_reserve_seconds": 240,
      "eye_forecast_machine_seconds": 224.44865629950073,
      "price_caps": 0,
      "price_keys": 0
    }
  ],
  "order": [
    "M61_A4",
    "M61_A1",
    "M62_K1",
    "M63_G1"
  ],
  "cap_seconds": 60,
  "witness_limit": 1000,
  "search": "byte-identical988 fallback adapter over unchanged981 engine; free83card naming; full action keyword domains; A27; nine933reset bodies",
  "shapes": {
    "1X": [
      24,
      24,
      24,
      5,
      9,
      5,
      20,
      20,
      20
    ],
    "1_25X": [
      30,
      30,
      30,
      6,
      11,
      6,
      25,
      25,
      25
    ],
    "SW": [
      24,
      24,
      24,
      5,
      9,
      5,
      40,
      40,
      40
    ]
  },
  "menu_rule": "P_SW/P_1_25X use existing984 frozen980real2000+decoy200, cropped to passing rung. P_1X deduplicate980opening cribs then944natural cribs in source order, retain first2000(maximum; minimum500); preserve absent prefixes as absent, never infer missing letters; existing200980decoys. This is a consumer of existing menus.",
  "gate_menu_rule": "500uniform sampled real entries per plant, hidden uniformly among complete frozen real menu; two nulls per plant each250nonhidden+hidden; all calls use passing rung, sparse944entries retain literal supplied length",
  "source_books": [
    {
      "book": 41005,
      "characters": 386798,
      "collapsed_sha256": "18d2e169af5c99c3afb2764c4e6e97df295bd2dd96aa86665a3b07cee1b57c18",
      "normalized_sha256": "e5268633b462a8aa1d7c191e1eac399f6a30d4d52a26517b7ba0d66217ae0b9d",
      "raw_sha256": "be9df43f6a6a9dd8939d61f3395043c285084333953ff6cad5c3f43e7466f7b0",
      "title": "The Great Court Scandal",
      "url": "https://www.gutenberg.org/cache/epub/41005/pg41005.txt"
    },
    {
      "book": 41006,
      "characters": 1104732,
      "collapsed_sha256": "6208b714b721e1ddc52f8af8df12f76394776bc8bf4eee123b512bd6535b4d7d",
      "normalized_sha256": "de46d74d2b03d17cd515332049c0680be5e30bdd8c0847044fbacf415cb2ceb2",
      "raw_sha256": "93eb2d40176d66e8e439bdb640d34c6dd9a91504376b02cbbfe323966ab9bbb7",
      "title": "The Fairy Mythology",
      "url": "https://www.gutenberg.org/cache/epub/41006/pg41006.txt"
    },
    {
      "book": 41007,
      "characters": 39739,
      "collapsed_sha256": "4b17520c880b7aa6575d77f9e94fa7b815c51e86a64c1304708a615e1d654d43",
      "normalized_sha256": "446cb0fe14eb9ae75e72ef51bbec0347f8b79829e468b0675f5f3e02e22b1c19",
      "raw_sha256": "eb622cdc82963ec15443e67029094a1942daf3e830f7676cd4d2751abd61e186",
      "title": "The Ku Klux Klan",
      "url": "https://www.gutenberg.org/cache/epub/41007/pg41007.txt"
    },
    {
      "book": 41008,
      "characters": 211990,
      "collapsed_sha256": "a5dd05a34d3d1ba032cc1583ee5ad6a1dcb9a919e9058209b1078e1f01990e32",
      "normalized_sha256": "62e82ea593b0e61dbd00a238dd9505a2e04237ac79e2c12557cd918cd0527d12",
      "raw_sha256": "bbaaa597ca082fca16b590ecd8fd713f72165f697a10fb5c4d75494e7d7c9c4a",
      "title": "The Great American Canals (Volume 2, The Erie Canal)",
      "url": "https://www.gutenberg.org/cache/epub/41008/pg41008.txt"
    }
  ],
  "seeds": {
    "hidden": "991400000+1000j+i",
    "source_key": "991410000+1000j+i; key seed+1000",
    "gate_menu": "991420000+1000j+i",
    "null": "991500000+1000j+4i+k",
    "null_menu": "991510000+1000j+4i+k",
    "eye_null": "991900000+4j+i",
    "eye_null_menu": "991910000+1000j+i"
  },
  "null_law": "unchanged981/904/759kernel and detector, protectedhistograms/openings/forks/no-doubles/isomorphspans/borders; synthetic masks additionally protect18plantedcopy pairs and borders; Eye parents detector-only; no replacementseeds",
  "success": ">=3of4exhaustive selected plaintexts with>=1007of1027correctcharacters; every residual legalciphertext equivalence certified by independentphysicalencrypter; all9messages re-encrypt exactly; uniqueplaintext requires exacttext. Every wrongentry and nullcall exhaustivezero. Each capped plant fails that planted case; any capped wrong/null control invalidates gate credit. Caps remainUNKNOWN,neverrejections.",
  "selection": "lexicographic(keyword,naming)across realmenu candidates; no LM/scoring",
  "seals": "all fourplants/eightnullgrids outputsealed before evaluatoranswerread; sameexecutor procedural separation,not OSblindness",
  "stage_limits": "gate calls stop by10200awake seconds; Eye calls stop by12900seconds;4h awake/300machine minutes; nextcall requires61sremaining;2numericalworkers; partialgrid uncredited; exactremaining entries in unsubmittedREQUEST_DRAFT_991",
  "eye": "best passing rung first then declaredpriororder;4certifiedEye-parentnulls each500seededrealentries BEFORE exactlyONEfrozen realmenu+atleast10percentexistingdecoys; no tuning/restarts; EYE_LOOSE if controlkey, EYE_PARTIAL forcap/uncovered, EYE_CANDIDATE forrealkey, otherwise EYE_EMPTY",
  "packet": {
    "hash_only": true,
    "parsed": false,
    "path": "/Users/vycdev/code/NoitaEyePuzzle-lane2/results/c1k1_eye_run_20261102/generated/EYE_INPUT.json",
    "sha256": "92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f"
  },
  "physical984_compatibility": "Pinned lfnm984_physical.py hardcodes CL action generator and cannot literally replay these different priors. Task-owned fpm991_984_replay.py preserves its card-position replay and substitutes only the frozen action generator; original file is immutable. Stage1original-chart encrypter and supplied-key unchanged search provide additional independentchecks.",
  "scripts": {
    "scripts/fpm991_984_replay.py": "6fac50f7c5a1647dfdd4820a5f12c7a34137b2483c76ad2f3072256c3ac31c59",
    "scripts/fpm991_campaign.py": "87f20e5504cb68ef96ffa28efe5e713549cee13ce18485924fdcffce275016d1",
    "scripts/fpm991_common.py": "70b079ceecef1dc2949949bdd80091e6c86b4d0fe7181f93a23bc20cba06b6ed",
    "scripts/fpm991_engine.cpp": "540d2445ea8d6dce5fefe07194ac2ad5e05def99d3c2113b3df7ca4be944344d",
    "scripts/fpm991_finish.py": "99f2ee7740760a5d33249805d4ecfde82c4eed045bbeee4f9176990a188eb6a3",
    "scripts/fpm991_freeze.py": "0934ebdce0dbf3606578e18f0984866cf3037ed6c2a0357807754d93dbf56b1d",
    "scripts/fpm991_generate.py": "d2f6573aa3cb74b46e770547cdbb387a596f96d8229a6c9c59e15a6110e04d91",
    "scripts/fpm991_ladder.py": "5620ac8cf4a6f64e0f46e3ef62c536d3980815969af6fab0294608bf743b5de4",
    "scripts/fpm991_menu.py": "4d1e17a14307971536d8ffebdcf9c9415dc683208979728f3ea2187d3ca53e15",
    "scripts/fpm991_models.py": "e0e16725ff7cb754feaa247e8f9cf2dfd4be5acb58854e41ff33c294e90de189",
    "scripts/fpm991_nulls.py": "b4cadf8158d139ad92004d6c81787947ef576906e07511be0fa7221b24ad9606",
    "scripts/fpm991_physical.py": "06ba9a255573c55a7405528244a53158eb5de6bd886bf5447ebffcdb314b266f",
    "scripts/fpm991_recount.py": "c3824926a7db88edd57026dc03041b8271ad3567be568ccb05d8ad97479f6fbc",
    "scripts/fpm991_search.py": "bcd610a1940f6c7599c6634a1f20b2c184a46c9860c89c95fa8cbe197ac7caac",
    "scripts/fpm991_setup.py": "fac5be82d2765d5d0e188be1b09ad94f043251e5e57777f0da8839632922b409",
    "scripts/fpm991_source.py": "b95ccb05d8279926caeb7eb23b04a0ef19ee845ff85925f3a489b81a3a860d55"
  },
  "pins_sha256": "1a04d4b91c2ab921d7415d196421139abe9e460dc209bb6663ffbeffea6325af"
}
