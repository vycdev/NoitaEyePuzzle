# Step956 BW owner gate

{
  "source_receipt_sha256": "5e3e488b3c8e8a7f33ac876957417089e150393ec5abff18415a475691cb5795",
  "lm_assets": {
    "results/cyclewalk_geometry_956_20261103/generated/books/text11.txt": "c7172a25460df6168670a3ac6c778482feb23546fabf24d05ba9d19dbb9256c8",
    "results/cyclewalk_geometry_956_20261103/generated/books/text84.txt": "be90ec7c7437871c4440f4a40f56e89665876053089719d049c35dfa8637779f",
    "results/cyclewalk_geometry_956_20261103/generated/lm27.npy": "80e170ca40f8420c3098cf767158461e2ac0fc6bc856ca96decd92b19a95f1db",
    "results/small_key_longjob_20261102/READABILITY_V3.md": "cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69"
  },
  "kind": "GATE",
  "models": [
    "P27",
    "P30",
    "P41",
    "PS",
    "GA",
    "GB",
    "LI",
    "BW"
  ],
  "books": [
    110,
    125,
    269,
    379
  ],
  "source_seed": 956200000,
  "key_seed": 956210000,
  "null_seed": 956220000,
  "seed_rule": "base+100*model position in frozen phase list+case; no resampling",
  "domain": {
    "P27": 850750,
    "P30": 850750,
    "P41": 850750,
    "PS": 850750,
    "GA": 850750,
    "GB": 850750,
    "LI": 850750,
    "BW": 4253750
  },
  "pilot": false,
  "files": {
    "scripts/cwg956_baseindependent.py": "7d6ade428eab6a08775addac17a53475da57cbd21d4549ae4fc06b86ad91d947",
    "scripts/cwg956_basemodels.py": "4ba6f9e362a8cdfb76547196e4ddd4f8de40212c5bdcf445700614c59c721fc9",
    "scripts/cwg956_basenative.cpp": "f7af4f57e84384608a5502cc2f840afe64ee8a0701e6efab9a9c82304bb85759",
    "scripts/cwg956_basenull_detect.cpp": "3a7c2c62dc7c626ec26f8af905704779dce389f84d1723d6218f81800a4d2084",
    "scripts/cwg956_basenull_kernel.cpp": "8c839fda1df45b95fcb9128424f4b3a4e7b047c21d52cbc9b016c4731776a356",
    "scripts/cwg956_basenulls.py": "ca608ba572a078c1064a07f8a9a94b68b1d41944f4b67114bf6fc3800d4692f0",
    "scripts/cwg956_basereadability.py": "a8e6c72f014322ddf785cf1c37c8b53ea1a92905c0d51de55b835318d694ad80",
    "scripts/cwg956_baserun.py": "79d82786baa2ccecfbcc25adab44df6facea9a916116a0629a25501f98bbb374",
    "scripts/cwg956_basesearch.py": "d57a7dc90564b7c7ef2c74e142e379d0ec4c6e86bb66a2d1ed47f02a0dd0ef2c",
    "scripts/cwg956_basesource.py": "e0b58db85c3d270f7218d0f6054bc66af4e3a4f05a8e644391029333d9d742a8",
    "scripts/cwg956_baseverify.py": "af748318cbfbd18193749378bdd90ed2e32fb7386a72f2f2e78a7e13ec564832",
    "scripts/cwg956_campaign.py": "8c7473045069b317004cb36765268ef168df2f8de3c8572c46a4e877cfcfec03",
    "scripts/cwg956_close.py": "9697f9168bc21f491f371f221ff73fd8f11138471c02b5aab30050b71aa9563b",
    "scripts/cwg956_common.py": "edffe8a6cee7604e1ad270ded5415f58adb325b3a261a3754d7d5eedd3f8dd86",
    "scripts/cwg956_eye.py": "ae8f502354ce5140e23bd8d07a9235523efb1461d5a5d294492cb32d21e87aa2",
    "scripts/cwg956_finish.py": "e39835c502932f351f7419fd9521e9999f35217983b77b2fc8327a5697c0be3d",
    "scripts/cwg956_freeze.py": "150f89b6f00ac96d8dfce0dd6ea6678dab7b7d8f8f9e9da298b3aa87a1c75f1b",
    "scripts/cwg956_independent.py": "4e30cc81938386fd28c4edbbb65258aeedbbdecd4297d8df2008d6fed9471cef",
    "scripts/cwg956_models.py": "c079a46f231486da30e52929f704a0acd4046798823f4a6b6ab71f0e531f5b45",
    "scripts/cwg956_native.cpp": "650fa2cf2a71c729b61b33a28c83750961665e066b08701ad20a56dd8907b2b1",
    "scripts/cwg956_oldgxindependent.py": "d9b83626a3159c5c987240d0400b19806072eab65090a36baa32ec94ecdfdf46",
    "scripts/cwg956_oldgxmodels.py": "9c39c7d159cc42c939233c2c03dd0a8fe7d6e53882d24e8354e17d83d8dfedd0",
    "scripts/cwg956_oldgxnative.cpp": "2fab68bb719be36bf81aa5d588901314895b048bb6df13c5d68f45eff3cd8c65",
    "scripts/cwg956_oldgxsearch.py": "dc9b1572ca778235139024d3d97da5a5883feaa9244387274a0b3bad9698256b",
    "scripts/cwg956_pair_complete.py": "b459c9011e7c9523262133219c3450e10b368403c04ff4bcd4c26689d2ad3f52",
    "scripts/cwg956_pairs.py": "9f428b475b4e27ed9b3d2b63d9a705fc6ca5c681a10bcabbe2f09252cd6d51a9",
    "scripts/cwg956_search.py": "15fc3610389c9788dee84d1f624bc59314b909d490558efbe3349fa616c538d5",
    "scripts/cwg956_setup.py": "3fae25e7ea7c7fbcc2a883cb4bba7a9bf88f8b39e3f6cff5112d284d5b7d8ea9",
    "scripts/cwg956_source.py": "db6a6cdb5e218fae8363500c462202390c11ec42b8c97283a2c542cd030dca79",
    "scripts/cwg956_sourceaudit.py": "da3ea6318c35dfb62523f1ec17d364666ca38676f2f0b4725757b182973cd146",
    "scripts/cwg956_sources.py": "b165f93c49bef70f413aa626885510e3d934a1d0120670334cdbd2c71e654123"
  },
  "binaries": {
    "census956.dylib": "b8201ef19f5bf66ac638bfb038b26884f1e036ee4e53c9241427f6f61ec194a6",
    "null956.dylib": "45bba2d40e03b5f7325ebfa8b9368ec15645048733e8d8df4c120b91e8109cb8"
  },
  "framing": {
    "lengths": [
      98,
      102,
      117,
      101,
      136,
      123,
      118,
      119,
      113
    ],
    "opening_forks": [
      [
        0,
        1,
        24
      ],
      [
        0,
        2,
        24
      ],
      [
        0,
        3,
        2
      ],
      [
        0,
        4,
        2
      ],
      [
        0,
        5,
        2
      ],
      [
        0,
        6,
        2
      ],
      [
        0,
        7,
        2
      ],
      [
        0,
        8,
        2
      ],
      [
        1,
        2,
        24
      ],
      [
        1,
        3,
        2
      ],
      [
        1,
        4,
        2
      ],
      [
        1,
        5,
        2
      ],
      [
        1,
        6,
        2
      ],
      [
        1,
        7,
        2
      ],
      [
        1,
        8,
        2
      ],
      [
        2,
        3,
        2
      ],
      [
        2,
        4,
        2
      ],
      [
        2,
        5,
        2
      ],
      [
        2,
        6,
        2
      ],
      [
        2,
        7,
        2
      ],
      [
        2,
        8,
        2
      ],
      [
        3,
        4,
        5
      ],
      [
        3,
        5,
        5
      ],
      [
        3,
        6,
        5
      ],
      [
        3,
        7,
        5
      ],
      [
        3,
        8,
        5
      ],
      [
        4,
        5,
        5
      ],
      [
        4,
        6,
        9
      ],
      [
        4,
        7,
        9
      ],
      [
        4,
        8,
        9
      ],
      [
        5,
        6,
        5
      ],
      [
        5,
        7,
        5
      ],
      [
        5,
        8,
        5
      ],
      [
        6,
        7,
        20
      ],
      [
        6,
        8,
        20
      ],
      [
        7,
        8,
        20
      ]
    ],
    "copied_pairs": "18 shifted34-unit pairs"
  },
  "solver": "Full finite census;120s production and120s independent recount per call,2000-key cap fails; unchanged953 fixed A27v3, descending4gram/numeric key selection; no source lookup, fitted chart or crib.",
  "success": "2/2 pilot or>=3/4 gate plants>=98% positional chars; every residual covered by complete legal alternative key reencrypting all bodies exactly; each returned key reencrypts exactly; unique plaintext exact; every null0legal keys; no caps. Pilot every null depth vector has at least one shortened component, unchanged components no credit.",
  "seal": "All outputs sealed before grading; procedural file separation, no OS or human blinding claimed.",
  "source_scope": "Fresh IDs against allowed inherited945-955 inventories, plus title/alias preflight. No unpublished952/954 source selection accessed; cannot certify disjointness from prohibited unpublished sources. Verbatim normalized public prose windows with artificial seams.",
  "utc": "2026-11-03T02:39:07.795588+00:00",
  "before_generation": true
}
