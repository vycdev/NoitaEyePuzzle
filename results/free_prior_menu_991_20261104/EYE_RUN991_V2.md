# Single conditional Eye menu991 — unchanged action/search/menu settings

{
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
  "cap_seconds": 60,
  "eye": "best passing rung first then declaredpriororder;4certifiedEye-parentnulls each500seededrealentries BEFORE exactlyONEfrozen realmenu+atleast10percentexistingdecoys; no tuning/restarts; EYE_LOOSE if controlkey, EYE_PARTIAL forcap/uncovered, EYE_CANDIDATE forrealkey, otherwise EYE_EMPTY",
  "gate_menu_rule": "500uniform sampled real entries per plant, hidden uniformly among complete frozen real menu; two nulls per plant each250nonhidden+hidden; all calls use passing rung, sparse944entries retain literal supplied length",
  "menu_rule": "P_SW/P_1_25X use existing984 frozen980real2000+decoy200, cropped to passing rung. P_1X deduplicate980opening cribs then944natural cribs in source order, retain first2000(maximum; minimum500); preserve absent prefixes as absent, never infer missing letters; existing200980decoys. This is a consumer of existing menus.",
  "null_law": "unchanged981/904/759kernel and detector, protectedhistograms/openings/forks/no-doubles/isomorphspans/borders; synthetic masks additionally protect18plantedcopy pairs and borders; Eye parents detector-only; no replacementseeds",
  "order": [
    "M61_A4",
    "M61_A1",
    "M62_K1",
    "M63_G1"
  ],
  "packet": {
    "hash_only": true,
    "parsed": false,
    "path": "/Users/vycdev/code/NoitaEyePuzzle-lane2/results/c1k1_eye_run_20261102/generated/EYE_INPUT.json",
    "sha256": "92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f"
  },
  "physical984_compatibility": "Pinned lfnm984_physical.py hardcodes CL action generator and cannot literally replay these different priors. Task-owned fpm991_984_replay.py preserves its card-position replay and substitutes only the frozen action generator; original file is immutable. Stage1original-chart encrypter and supplied-key unchanged search provide additional independentchecks.",
  "pins_sha256": "1a04d4b91c2ab921d7415d196421139abe9e460dc209bb6663ffbeffea6325af",
  "priors": [
    {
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
      "action_keywords": 729,
      "decoy_digest": "cfb115ea5ec589516562b34521800493e9d40838d3fc7bef2e8f0700914c219a",
      "estimate_seconds": 0.0617512499957229,
      "eye_calls": 4200,
      "eye_forecast_machine_seconds": 259.3552499820362,
      "gate_calls": 4008,
      "gate_forecast_machine_seconds": 487.4990099828574,
      "median_wrong_seconds": 0.04435495800134959,
      "menu_decoy": 200,
      "menu_digest": "b38df0c667304c0bb20440e8f828a1ac765f3af67449b6a4c9ceb33976a0a67c",
      "menu_real": 2000,
      "model": "M61_A4",
      "p95_rule": "conservative nearest-rank empirical95percentile of16menu calls",
      "p95_wrong_seconds": 0.04940099999657832,
      "positive_call_cap_reserve_seconds": 240,
      "price_caps": 0,
      "price_keys": 0,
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
      ]
    }
  ],
  "scripts": {
    "scripts/fpm991_984_replay.py": "6fac50f7c5a1647dfdd4820a5f12c7a34137b2483c76ad2f3072256c3ac31c59",
    "scripts/fpm991_campaign.py": "87f20e5504cb68ef96ffa28efe5e713549cee13ce18485924fdcffce275016d1",
    "scripts/fpm991_common.py": "70b079ceecef1dc2949949bdd80091e6c86b4d0fe7181f93a23bc20cba06b6ed",
    "scripts/fpm991_corrected_campaign.py": "5035fe437f96cf7501d719fa227b4ea89d9f6ecc352c8a5d54389186ad1a82e2",
    "scripts/fpm991_corrected_finish.py": "b067ea0805f34aa5a15c2b0215b5c2dbf836d2770f9c7ba718d2379393b36911",
    "scripts/fpm991_corrected_freeze.py": "857b84b225457a03fdcb822f594e8afb88f621cf343fd7764864e7cc93faf4da",
    "scripts/fpm991_corrected_recount.py": "67f6220eb29c1292120fae95001f5f817bcf59cb009579677a298233e6f34023",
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
  "seals": "all fourplants/eightnullgrids outputsealed before evaluatoranswerread; sameexecutor procedural separation,not OSblindness",
  "search": "byte-identical988 fallback adapter over unchanged981 engine; free83card naming; full action keyword domains; A27; nine933reset bodies",
  "seeds": {
    "eye_null": "991900000+4j+i",
    "eye_null_menu": "991910000+1000j+i",
    "gate_menu": "991620000+1000j+i",
    "hidden": "991600000+1000j+i",
    "null": "991700000+1000j+4i+k",
    "null_menu": "991710000+1000j+4i+k",
    "source_key": "991610000+1000j+i; key seed+1000"
  },
  "selection": "Lexicographic(keyword,naming)among complete returned witnesses within60seconds; no corpus/LM score; all outputs globally sealed before answers.",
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
  "source_books": [
    {
      "book": 41009,
      "characters": 268612,
      "collapsed_sha256": "4df5575aaa5f28ad3db75bd3a9db8788bf0c3eae61a095766279797ffc243169",
      "normalized_sha256": "fb741f4d8faedd270b7ebe356264cb6dbe93f48ef251726b9c71236b71183477",
      "raw_sha256": "120d3daa8b5851f262d1530b452bcf81cea7f460b3f77344eac3f5cbda2598c4",
      "title": "A Rose of Yesterday",
      "url": "https://www.gutenberg.org/cache/epub/41009/pg41009.txt"
    },
    {
      "book": 41010,
      "characters": 342386,
      "collapsed_sha256": "c8c261dc5c2abb67151080e0f2a8f2a5f8f34647c2f1d192ce841c3817801ee2",
      "normalized_sha256": "d8f73e030dc383d2dc21eaf3ee2105e460cdbc2cbf2ba77d97d5cca2c2933006",
      "raw_sha256": "2759f100b19efb3305426d134a7740d67da8830d49763235bca52181870aeb7f",
      "title": "A Colony of Girls",
      "url": "https://www.gutenberg.org/cache/epub/41010/pg41010.txt"
    },
    {
      "book": 41011,
      "characters": 264676,
      "collapsed_sha256": "3561a37b6b8737734d5896cfd6b05f06d44092b2261fab18b611e68385dc0486",
      "normalized_sha256": "61bafe3ac5f6d6ada75387354e17fbaca4484cd9df87815a903f90293d5f64c3",
      "raw_sha256": "93dc53fdc8cbfb51bd4923de08361c4e042593cfa84a8d040bdd36fbb562a709",
      "title": "Pony Tracks",
      "url": "https://www.gutenberg.org/cache/epub/41011/pg41011.txt"
    },
    {
      "book": 41012,
      "characters": 213617,
      "collapsed_sha256": "8ac0413a7945e5f1fee8594133e3ae658e99b0da0eef0dcf185574b2f4049781",
      "normalized_sha256": "d6b6de32fbd1a70c47a12a4cb456296398c605361f4d4bed9275031e4885acc7",
      "raw_sha256": "b35ad4a06059a478392507dbc4282d133adf309757dc207dd64be28db4a91079",
      "title": "The Wonderful Story of Washington",
      "url": "https://www.gutenberg.org/cache/epub/41012/pg41012.txt"
    }
  ],
  "stage_limits": "gate calls stop by10200awake seconds; Eye calls stop by12900seconds;4h awake/300machine minutes; nextcall requires61sremaining;2numericalworkers; partialgrid uncredited; exactremaining entries in unsubmittedREQUEST_DRAFT_991",
  "step": 991,
  "success": "At least3of4selected complete physical witnesses emitted within the frozen60s call recover>=1007/1027characters. Selected means lexicographically minimum(keyword,naming)among returned complete witnesses, whether or not the census finishes. Every remaining difference must have a legal-key ciphertext-equivalence certificate; planted and recovered texts re-encrypt all1027values with Stage1independent encrypter. A uniqueplaintext requires exacttext. All called wrong-entry and null controls must exhaust with zero keys. A capped positive census does not invalidate a valid selected recovery; a capped no-witness plant fails recovery and remains UNKNOWN for absence. No claim of exhaustive keys or uniqueness is made from a capped census.",
  "witness_limit": 1000,
  "correction": {
    "reason": "Original freeze copied an extra exhaustive-positive-census condition from984. The owner rule specifies recovery accuracy, legal equivalence and physical replay within budget; it does not require the enumeration of all alternatives to finish after a valid selected witness is returned.",
    "original_freeze_commit": "d9a626ca6322ecdc1b33537b38f98d76b2eb22c0",
    "original_freeze_sha256": "8efe033cb48addfaa9cab7580a9d4133ca2abb569ca52a5cb0ed9f2b5a6967c8",
    "original_result_sha256": "7be9fb36c96144f621da8c85578b9cbecaf5810d6b9ccdef132862ac3cf379c3",
    "original_cohort_regraded": false,
    "affected": [
      "M61_A4"
    ],
    "not_retried": [
      "M61_A1:two original cases returned no witness; genuine2/4failure remains"
    ],
    "replacement": "Four new M61_A4plants, four additional disjoint books, new seeds; all settings/source law/search/menu/caps unchanged; complete new output grid sealed before evaluator answers.",
    "original_results": {
      "eye_authorized": [],
      "rows": [
        {
          "calls": 4008,
          "complete": true,
          "label": "GATE_FAIL",
          "model": "M61_A4",
          "passed": false,
          "recoveries": 2,
          "rows": [
            {
              "book": 41005,
              "caps": 1,
              "control_caps": 0,
              "correct": [
                1027
              ],
              "equivalence_certified": true,
              "hidden_index": 1416,
              "null_entries": 502,
              "null_keys": 0,
              "plant": 0,
              "plant_entries": 500,
              "recovery": false,
              "residual_count": 0,
              "right_status": "UNKNOWN",
              "unique_key": false,
              "wrong_keys": 0
            },
            {
              "book": 41006,
              "caps": 0,
              "control_caps": 0,
              "correct": [
                1027
              ],
              "equivalence_certified": true,
              "hidden_index": 1114,
              "null_entries": 502,
              "null_keys": 0,
              "plant": 1,
              "plant_entries": 500,
              "recovery": true,
              "residual_count": 0,
              "right_status": "EXHAUSTIVE",
              "unique_key": true,
              "wrong_keys": 0
            },
            {
              "book": 41007,
              "caps": 0,
              "control_caps": 0,
              "correct": [
                1027
              ],
              "equivalence_certified": true,
              "hidden_index": 1298,
              "null_entries": 502,
              "null_keys": 0,
              "plant": 2,
              "plant_entries": 500,
              "recovery": true,
              "residual_count": 0,
              "right_status": "EXHAUSTIVE",
              "unique_key": true,
              "wrong_keys": 0
            },
            {
              "book": 41008,
              "caps": 1,
              "control_caps": 0,
              "correct": [
                1027
              ],
              "equivalence_certified": true,
              "hidden_index": 1407,
              "null_entries": 502,
              "null_keys": 0,
              "plant": 3,
              "plant_entries": 500,
              "recovery": false,
              "residual_count": 0,
              "right_status": "UNKNOWN",
              "unique_key": false,
              "wrong_keys": 0
            }
          ],
          "rung": "1_25X"
        },
        {
          "calls": 4008,
          "complete": true,
          "label": "GATE_FAIL",
          "model": "M61_A1",
          "passed": false,
          "recoveries": 2,
          "rows": [
            {
              "book": 41005,
              "caps": 1,
              "control_caps": 0,
              "correct": [],
              "equivalence_certified": false,
              "hidden_index": 1769,
              "null_entries": 502,
              "null_keys": 0,
              "plant": 0,
              "plant_entries": 500,
              "recovery": false,
              "residual_count": 0,
              "right_status": "UNKNOWN",
              "unique_key": false,
              "wrong_keys": 0
            },
            {
              "book": 41006,
              "caps": 1,
              "control_caps": 0,
              "correct": [],
              "equivalence_certified": false,
              "hidden_index": 694,
              "null_entries": 502,
              "null_keys": 0,
              "plant": 1,
              "plant_entries": 500,
              "recovery": false,
              "residual_count": 0,
              "right_status": "UNKNOWN",
              "unique_key": false,
              "wrong_keys": 0
            },
            {
              "book": 41007,
              "caps": 0,
              "control_caps": 0,
              "correct": [
                1027
              ],
              "equivalence_certified": true,
              "hidden_index": 1588,
              "null_entries": 502,
              "null_keys": 0,
              "plant": 2,
              "plant_entries": 500,
              "recovery": true,
              "residual_count": 0,
              "right_status": "EXHAUSTIVE",
              "unique_key": true,
              "wrong_keys": 0
            },
            {
              "book": 41008,
              "caps": 0,
              "control_caps": 0,
              "correct": [
                1027
              ],
              "equivalence_certified": true,
              "hidden_index": 1159,
              "null_entries": 502,
              "null_keys": 0,
              "plant": 3,
              "plant_entries": 500,
              "recovery": true,
              "residual_count": 0,
              "right_status": "EXHAUSTIVE",
              "unique_key": true,
              "wrong_keys": 0
            }
          ],
          "rung": "1_25X"
        }
      ]
    }
  }
}
