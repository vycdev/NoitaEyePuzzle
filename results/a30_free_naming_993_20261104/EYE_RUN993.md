# Frozen conditional single Finnish Eye menu993

{
  "step": 993,
  "build": {
    "binary_sha256": "353fd3b510c3bd4a9e46ed18fe63f2ba1936ee88193f1d2de91b8a4b59905822",
    "engine_source_sha256": "30ce96173c2509143ac31c53da58462599bcc8ae70f0ad329bc874b0718bf268",
    "tables": [
      {
        "bytes": 2241000,
        "keywords": 900,
        "model": "M61_A4",
        "sha256": "ba1da87b3fc157f9a686cb42675c28ba1cc1f4f707ab79d6d247939c52abc9f0"
      },
      {
        "bytes": 896400,
        "keywords": 360,
        "model": "M61_A1",
        "sha256": "f1692898789c50ead163595be6e7b8f37003c0caaa7b0434f2037a08eba431c1"
      },
      {
        "keywords": 810000,
        "model": "CL",
        "native": true
      }
    ]
  },
  "priors": [
    {
      "model": "M61_A4",
      "action_keywords": 900,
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
          26,
          27,
          28,
          29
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
          26,
          27,
          28,
          29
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
      "menu_digest": "67485de8561b956e2e4a53794e7bd082894bc34395736e8479cb8844522b169e",
      "decoy_digest": "d50bbaacf3b11099c3961d74b0d8d97019ed58646653abf9d0043cfb957d9a62",
      "median_wrong_seconds": 0.06342733299243264,
      "p95_wrong_seconds": 0.0934982500039041,
      "p95_rule": "nearest rank ceil(.95*16)=16",
      "estimate_seconds": 0.11687281250488013,
      "gate_calls": 4008,
      "eye_calls": 4200,
      "gate_forecast_machine_seconds": 708.4262325195596,
      "eye_forecast_machine_seconds": 490.86581252049655,
      "positive_call_cap_reserve_seconds": 240,
      "price_caps": 0,
      "price_keys": 0
    },
    {
      "model": "M61_A1",
      "action_keywords": 360,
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
          11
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
          26,
          27,
          28,
          29
        ],
        [
          0
        ],
        [
          0
        ]
      ],
      "rung": "SW",
      "shape": [
        24,
        24,
        24,
        5,
        9,
        5,
        40,
        40,
        40
      ],
      "menu_real": 2000,
      "menu_decoy": 200,
      "menu_digest": "67485de8561b956e2e4a53794e7bd082894bc34395736e8479cb8844522b169e",
      "decoy_digest": "d50bbaacf3b11099c3961d74b0d8d97019ed58646653abf9d0043cfb957d9a62",
      "median_wrong_seconds": 0.042925624999043066,
      "p95_wrong_seconds": 0.069550441,
      "p95_rule": "nearest rank ceil(.95*16)=16",
      "estimate_seconds": 0.08693805125000001,
      "gate_calls": 4008,
      "eye_calls": 4200,
      "gate_forecast_machine_seconds": 588.44770941,
      "eye_forecast_machine_seconds": 365.13981525,
      "positive_call_cap_reserve_seconds": 240,
      "price_caps": 0,
      "price_keys": 0
    }
  ],
  "order": [
    "M61_A4",
    "M61_A1",
    "CL"
  ],
  "cap_seconds": 60,
  "witness_limit": 1000,
  "search": "A30parameterized981engine and988adapter; fullyfree83cardnaming; exactcrib; legalityonly; fullactiondomain; nine933resetbodies",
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
  "menu_rule": "Only frozen980A30menu, literal passing-rung cuts; discard too-shortentries, never extend. All usable real entries plus all usable200existingdecoys; no alternate menu.",
  "gate_menu_rule": "500uniformsampledrealentries per plant with hiddenentry included; two nullsamples per plant each250nonhidden+hidden,251calls. Fourfreshplants andeightnullsamples total4008calls perprior.",
  "source_books": [
    {
      "book": 79729,
      "characters": 156213,
      "collapsed_sha256": "d3dabfa1f10d3e7badade69ce31aacf9fc2126aef060e3c5d3670dcd8380e9c8",
      "normalized_sha256": "c32b257ed3870cfa9fe3320e9741d3e485c4379860e5e707abe4f149667f748a",
      "raw_sha256": "128d8495ca532f185b221c1805f9aa3f3ae3d666880ffc8be945d4f00fd189b2",
      "title": "Naurun loppu",
      "url": "https://www.gutenberg.org/cache/epub/79729/pg79729.txt"
    },
    {
      "book": 79524,
      "characters": 201514,
      "collapsed_sha256": "10bb92049673c3fb9a887cfa896a35d7ec838d8f8c9899aed581a520fed2d9ad",
      "normalized_sha256": "0184bb4ea030ea1ddcc6f0b07dd93e88dda4ba1a9e6abafd6487b7d1a54e9a56",
      "raw_sha256": "5ab750b7f5e4b610d6eaa4543b1c695a2031fbfedc2c12e5b34714ee6102567d",
      "title": "Jerusalemin suutari",
      "url": "https://www.gutenberg.org/cache/epub/79524/pg79524.txt"
    },
    {
      "book": 79522,
      "characters": 160502,
      "collapsed_sha256": "bb8cf1708291bbc4e3ff9ba9c4fd62f49cc37d20f5ecd5956a362191e7049268",
      "normalized_sha256": "1f107f42aab14c102d7ede1305185c04d24a4f793532c2108a7c6f2503ff92b8",
      "raw_sha256": "639da086f1af19a972fbf757c8de857836a17506c95688638e6959359b1d771d",
      "title": "Sanomalehtimiehet",
      "url": "https://www.gutenberg.org/cache/epub/79522/pg79522.txt"
    },
    {
      "book": 79521,
      "characters": 39992,
      "collapsed_sha256": "eafc8aae03d2f108ccae15b394e0c84aa6dddc6c26eda018a38734f0090d166f",
      "normalized_sha256": "102e593047809f1092016f083cd3f30645fd4e0284084ac32565e8bec7f69dcf",
      "raw_sha256": "4356d8ebb4aae90358e73eadba92d33e0539fab2c0e04f9fc8a874ca46446ca9",
      "title": "Erkki",
      "url": "https://www.gutenberg.org/cache/epub/79521/pg79521.txt"
    }
  ],
  "seeds": {
    "hidden": "993400000+1000j+i",
    "source_key": "993410000+1000j+i; key seed+1000",
    "gate_menu": "993420000+1000j+i",
    "null": "993500000+1000j+4i+k",
    "null_menu": "993510000+1000j+4i+k",
    "eye_null": "993900000+4j+i",
    "eye_null_menu": "993910000+1000j+i"
  },
  "null_law": "Unchanged981/904/759detectorandkernel. Perbodyhistograms;fixedopenings/forks;nodoubles;detectedisomorphspansandborders. Synthetic parents additionally protect18plantedcopy pairs+borders; Eye parents detectoronly. No replacementseeds.",
  "success": "Atleast3of4selectedcompletephysicalwitnesses emittedwithin60s recover>=1007/1027characters. Everyresidual has legal-key ciphertext-equivalence certificate: both planted and selected keys reencrypt all1027values exactly using Stage1independentphysicalencrypter. Uniqueplaintext requires exacttext. A cappedpositivecensusdoesnotinvalidate a validselectedwitness. Cappednowitnessplant failsrecovery. Everycalledwrongentry/nullmustexhaustempty. Anycontrolcap preventscredit and staysUNKNOWN. No failedgateretry.",
  "selection": "Smallest numeric(keyword,naming)among complete physical witnesses returned by all500realentrycalls; noLM; positivecensus maycap after witness, but no additionalbudget or rerun.",
  "seals": "Allfourplant/eightnullgrids sealed before evaluatoranswers; sameexecutorproceduralseparation,notOSblindness.",
  "stage_limits": "Gateby10200awake seconds; Eyeby12900; total14400awake/18000conservativemachineseconds,2workers. Nextpairneeds61spluscloseoutmargin. All uncovered entries in unsubmittedREQUEST_DRAFT_993. CL combinedgate+Eye forecast must fit3:35beforeadmission.",
  "eye": "Bestpassingrungfirst,thenA4/A1/CL. FourcertifiedEye-parentnulls each500seededrealentriesbeforeONEfrozenrealmenu+200existingdecoys. EMPTYonlyifallentriesexhaustempty; partialforanycap/uncovered. Anywitness independentphysicalreplay plusfixed-keyunchangedsearch. StopandreviewforTier2ifreadable.",
  "packet": {
    "path": "/Users/vycdev/code/NoitaEyePuzzle-lane2/results/c1k1_eye_run_20261102/generated/EYE_INPUT.json",
    "sha256": "92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f",
    "hash_only": true,
    "parsed": false
  },
  "scripts": {
    "scripts/a30fn993_a27check.py": "6029c93723ca2ee6d560c585cf975d011f6709a668c3127becae08c18659f6c0",
    "scripts/a30fn993_campaign.py": "613cb510f263e069e917bccd9ecc471d0ef9710c980ab4146f83b707ea9a7452",
    "scripts/a30fn993_common.py": "f0635c72d9647fb33dd27e759bbcf0ab7bdc951db5a93f668ccbd8a7ce0c5d38",
    "scripts/a30fn993_controls.py": "06a8fad087e0be6746fb9fd5413a858c5becab374549147c91e8264d64b00e04",
    "scripts/a30fn993_engine.cpp": "30ce96173c2509143ac31c53da58462599bcc8ae70f0ad329bc874b0718bf268",
    "scripts/a30fn993_finish.py": "78045c4acd1892c2f382c3566c61bb943e2ff8eee8e935e986f9cdf44d54f529",
    "scripts/a30fn993_freeze.py": "b0e13c594c936a22f8eaebc273d8f1e2520176be031313986ddd52990d7b9c17",
    "scripts/a30fn993_generate.py": "e1efea7a1e09fad421f9a64fd3948c61a5aa05bbd4b278cba6ea613152434241",
    "scripts/a30fn993_ladder.py": "f5c6101e4fa6976d133effe4e71a61879dead82a79295a94d87f1f12c0da655c",
    "scripts/a30fn993_menu.py": "47b268c6bfb436965438dc9fc8948ea791c279bf50f6149f99528d919bdd3edd",
    "scripts/a30fn993_models.py": "bbcfe473762d382fb0abf25bdd78ac0e23b22761b8cd79ff12af754107cefacf",
    "scripts/a30fn993_nulls.py": "7b772670fcb238487bdfb7aab37e698905027e114944122354c4bbc6da02f990",
    "scripts/a30fn993_physical.py": "042b7b7c9cff8a3d0402ae28300fd30df1a3db5f04d90b2e410b925ba55c5e41",
    "scripts/a30fn993_recount.py": "e78fd98d594959c0752c94f24013ff70223922a214e7d432eced096128f3a96f",
    "scripts/a30fn993_search.py": "348c89a8caaa8b78f30343e50b6fc026e8d2e5bdc20cd140b0e759e528211a6a",
    "scripts/a30fn993_setup.py": "35696c8af5f2e0e66a85b1d423ac65d39dcbd48589f37103d27e4392085f98cd",
    "scripts/a30fn993_source.py": "e5e8bc4bd92a871f9575a6e29fabc52f55437f04e2df124fd09c462345490828"
  },
  "pins_sha256": "63f511c5906de34232324cc8dbb9f3fbc37fd856e5a18b1d112e109865342662",
  "port_freeze_commit": "4819fec91",
  "earlier_worker_deviation": {
    "audit_status": "Finished; no helper remains",
    "duration_upper_seconds": 30,
    "event": "Optional finite action-equation audit launched while the two-slot ladder scheduler was active; this briefly admitted a third task-owned numerical worker.",
    "extra_machine_seconds_charged": 30,
    "impact": "No model, source, seeds, call cap, output selection or null law changed. Positive calls kept the same60snativewallcap. Subsequent gate/Eye stages retain only the two-slot solver. Workerlimitcomplianceisnotclaimedforthebriefauditinterval.",
    "other_processes_touched": false,
    "utc": "2026-11-04T01:24:38.784565+00:00"
  }
}
