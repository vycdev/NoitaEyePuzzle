# Marathon64 PF owner gate

{
  "kind": "GATE",
  "models": [
    "AL",
    "BE",
    "TR",
    "WH",
    "HE",
    "EN",
    "JE",
    "VI",
    "PF",
    "BR"
  ],
  "books": [
    113,
    1155,
    2020,
    2097
  ],
  "pilot": false,
  "source_seed": 958200000,
  "key_seed": 958210000,
  "null_seed": 958220000,
  "seed_rule": "base+100*model index in frozen phase list+case; no resampling",
  "files": {
    "scripts/m64_audit_synthetic.py": "d268a335b3e31c08ac7c4cbc82707328b0a807e5e4483f154d944e25fb00b5fa",
    "scripts/m64_campaign.py": "0d2a536763628cfbd712eaed89a680ab26bbebe65ee5db1ef7d0863a7c22dca3",
    "scripts/m64_eye.py": "1488255ae5f85110e9effb0f9ae01e1ddf028b8da3261d4d4ce52fe4fa70317c",
    "scripts/m64_inequivalence.py": "3d23b2f3c39dd5a3167f38bc800d067ed4498e01267e9f34a9e9cdbd76e52381",
    "scripts/m64_models.py": "736a7cfb8859d0d42a370a46a68c6bb11f1866dbe9313069ab7e0274135c555d",
    "scripts/m64_native.cpp": "af15b418b4bc17db35edf02de9142a9bd70052ff63a5b5bfbb913ee9871c3b85",
    "scripts/m64_old61_models.py": "ef53a8b1b31af546af0b701a6c0cb6823f97e762eeff37928bc5433ff51f2646",
    "scripts/m64_old61_native.cpp": "50d738675463492db5430cb451e9f2b35864fe13a984fcfead675a838a9827e7",
    "scripts/m64_old62_models.py": "2d749eccfaec2b8056c7df54431e9338c64e5363715a5778e5604438f012f0df",
    "scripts/m64_old62_native.cpp": "16ffba7bc14fcd339516b6f20a274d709ec46fb1b269b751f7b5516960dbf2c4",
    "scripts/m64_pin_baseindependent.py": "ed092ac08112f57925b018b23e76f5504c5998cf3a6cd893af7cc155f781cd68",
    "scripts/m64_pin_basemodels.py": "ed535770023e79362ae53abc5f3a085424d09ce4bd350116c39d35741c2c3f10",
    "scripts/m64_pin_basenative.cpp": "f7af4f57e84384608a5502cc2f840afe64ee8a0701e6efab9a9c82304bb85759",
    "scripts/m64_pin_basenull_detect.cpp": "3a7c2c62dc7c626ec26f8af905704779dce389f84d1723d6218f81800a4d2084",
    "scripts/m64_pin_basenull_kernel.cpp": "8c839fda1df45b95fcb9128424f4b3a4e7b047c21d52cbc9b016c4731776a356",
    "scripts/m64_pin_basenulls.py": "e58ca7d23551304b8e331399bfc45e1d345efb40b93fb90a18657b6215e82832",
    "scripts/m64_pin_basereadability.py": "7a7f6be9e7e00d3879f6ff21a8b0e9be9486c6abc85d729126ee7bac4dbf8747",
    "scripts/m64_pin_basesearch.py": "c84d7a2967c59cf7fa1d75f58194b2a698a796b4db7cb312612ff536daa419de",
    "scripts/m64_pin_baseverify.py": "3a9e20980706acd96d1980c3020ce4a2c7ba92d7790652810aa007373baec6e4",
    "scripts/m64_pin_common.py": "1dc47958bee758ad6d6f009dd36f5f03ee86941f0edc7f1a8bef9c1c2ded3166",
    "scripts/m64_pin_independent.py": "646fc98e88425313af164ee0f06556b2471f644b8f7814448f03ebb259b383a2",
    "scripts/m64_pin_models.py": "a513fb39b420fa29dcccf3e68c63d7758e60a85d340dbc520f6d890e0a47c4a5",
    "scripts/m64_pin_native.cpp": "650fa2cf2a71c729b61b33a28c83750961665e066b08701ad20a56dd8907b2b1",
    "scripts/m64_pin_oldgxindependent.py": "4cb3c28da81ed3d936fe59baddb74f9d3bf56730f232d7250c77f1c838f4d457",
    "scripts/m64_pin_oldgxmodels.py": "3f3016fa0bcc1cc3af7633c2dade2d55ed90aa35c465d5bd3905875c60876029",
    "scripts/m64_pin_oldgxnative.cpp": "2fab68bb719be36bf81aa5d588901314895b048bb6df13c5d68f45eff3cd8c65",
    "scripts/m64_pin_oldgxsearch.py": "bae52f1b1cca836f9281fd91bafd1abbf8684a01ed35daa47d0ced480233ebfa",
    "scripts/m64_pin_search.py": "d066f10d5a2f78116c52f53b5d0f744ec0b0c00cf2bf7024af11b2a447d6a8e6",
    "scripts/m64_propose.py": "87931d8b99454fe780e95ff5dc83ad1767bddbab190ed3376418617b6b96a5a6",
    "scripts/m64_recount.cpp": "206756e9498270b35249e7bab91426978fb72fe3aa4870a9191c5ddeaa5d38b7",
    "scripts/m64_search.py": "1ef3ff8bebc51ec4eb05df18f0f1f2196e8aee69bc1de37ea9a08c5cbdaf5a9d",
    "scripts/m64_source.py": "252bc8b198f22a4338e44f02a3f017af6119ad21e72b78941fec06873320aaee",
    "scripts/m64_stage0.py": "e4733f2c81c7de21c503d6c96b0a7fac23a64df31977720084cec6c0e69a6b09",
    "scripts/m64_stage2.py": "d085928682cdb1de36dbe19eb5bf447ebf6a1bbaba0d77653dcad9e42567fd61"
  },
  "binary_sha256": "89931239ab93198a07e3aaa0a4c97e59e2f41b2268d1fd866c29cb89bf788a35",
  "null_binary_sha256": "c3dd43bc7186827fa608432ec9d7dc50f4ca4b783eae695d94d72c09711d2832",
  "source_sha256": "55484e7b5ed1bdd87fe0673fc51886261ab9ce68ad4a02b5967244167776557f",
  "domain": {
    "AL": 181521,
    "BE": 181521,
    "TR": 181521,
    "WH": 181521,
    "HE": 181521,
    "EN": 181521,
    "JE": 181521,
    "VI": 181521,
    "PF": 181521,
    "BR": 181521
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
    "copies": "18 shifted34-character pairs"
  },
  "solver": "Exhaustive full finite domain; independent reversed domain reconstructs every action/naming.900 seconds per production/recount call,10000 legal key cap means INCOMPLETE. Unchanged917/953 A27v3 and T-only books11/84, descending4gram then numeric key; no crib, source lookup or prefix language pruning.",
  "lm_sha256": "80e170ca40f8420c3098cf767158461e2ac0fc6bc856ca96decd92b19a95f1db",
  "readability_sha256": "cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69",
  "success": "2/2 pilot or >=3/4 gate plants >=98% positional plaintext; every difference certified by a complete alternative legal key reencrypting all ciphertext exactly. Every recovered key reencrypts exactly; unique plaintext requires exact recovery. Every null zero legal keys. No caps. Pilot every null depth vector must have at least one shortened component (953 fresh-cohort correction).",
  "null_law": "Unchanged904/759 block-preserving null with detector spans and additional18 synthetic planted pairs/borders. Histograms,exact opening forks,no doubles,common block relabelling,nonidentity independently certified before search. Eye law uses detector only.",
  "seal": "All outputs across phase sealed before answer grading. Separate input and answer paths; same-executor procedural separation, no OS/human blinding claim.",
  "utc": "2026-11-03T03:31:13.536073+00:00",
  "before_generation": true
}
