# Marathon65 SG24 owner gate

{
  "kind": "GATE",
  "models": [
    "G17",
    "CT3",
    "G41",
    "CP9",
    "MV3",
    "SG24",
    "CS8",
    "SG6"
  ],
  "books": [
    135,
    730,
    766,
    1400
  ],
  "pilot": false,
  "source_seed": 963200000,
  "key_seed": 963210000,
  "null_seed": 963220000,
  "seed_rule": "base+100*model index in frozen phase list+case; no resampling",
  "files": {
    "scripts/m65_campaign.py": "0256bccba0394d95501dee2e67421ca7d464844d57cee58b26658fc67e6604ea",
    "scripts/m65_common.py": "234070f89a99069d7c46a8af6af5c291213ad284c46cc159e923b3f9c95fe647",
    "scripts/m65_control.py": "adb9ef9de81d541e6d095493272a8ac8af5c1197bc0b54973fcef845d3e688d2",
    "scripts/m65_eye.py": "2555690c41d9a386ba76ab706749796ce7d6b1b34f058f50c684ab026b0c3d36",
    "scripts/m65_hist938_models.py": "3b89429c42eb33731fd1e6ce4cbaef6454ac60faf80283516b85f7d0755ddfc3",
    "scripts/m65_hist943_models.py": "afb01693ac659784de64cee3d3c47f33231a3ca757f4f8a43170c6636b482ec6",
    "scripts/m65_hist945_models.py": "904a6b4a31353510d4ac640b96a73307f9b0cdbbefac88dee6a415c760f12ac7",
    "scripts/m65_hist953_independent.py": "78b324e89700cac2440f5c1a594a722fab0645a154a7d0bd05b3d3fe4c34b729",
    "scripts/m65_hist953_models.py": "2defffd93c896fcd49eec80d4833e92cb87e07483cb9d512bc09d66b2d1129cc",
    "scripts/m65_hist953_search.py": "e607d9c0e496b7ccce8b90e6502f1ae3eb51480402ea4f2c40f6a3b1da0302a7",
    "scripts/m65_hist955_independent.py": "56fa42306f7c20980c72f50b07c229cdb8149b7ac3c68aa8966dce9d3a954317",
    "scripts/m65_hist955_models.py": "3a9178faf8bdbb1cf82a6bdc793ae01b915780b8d24d1484ee6037147d5ccc3f",
    "scripts/m65_hist955_search.py": "2f126ba6963c8dd38f54f3dac75fe0c4aeed319835af2159ea866a7bbdff0873",
    "scripts/m65_hist956_independent.py": "8bc9c8ae4dd0e988b016df3585991092b7db9db590bbed2658c2e9073e56e11f",
    "scripts/m65_hist956_models.py": "fff768470f62f94186cb9fba8c2a6e56fb82ead09270ba8e12b812bf9437f753",
    "scripts/m65_hist956_search.py": "7e9c1099c7fefadd22977c9b0c80c7a9036caf434e26c7e1b81a7bcf00259068",
    "scripts/m65_hist958_models.py": "ba26966693d4047961ccd40bf172b914f84f06f02547ce7b41096c3f8ecca441",
    "scripts/m65_hist958_search.py": "2316a814e7feaf585bb48e4f9b60a5e3a9627487e3a3e74daa24597d2bca5171",
    "scripts/m65_inequivalence.py": "0fd454db5f79a0a803c5239aa44861b98b91904b93da4e6d99c8d364a042c980",
    "scripts/m65_models.py": "6adeddd9eda23ea7a70c0324a638723f61704dd2ddc7a150419af33aae1b77cf",
    "scripts/m65_native.cpp": "2b15fdb4fd7ec4c161605ae4da7fbd6e5a0d14a470ee718c132d43446e93673b",
    "scripts/m65_nulls.py": "7ab898bc77c154aef035264a24a1d185150566ae70396af64b37cb4445684f5e",
    "scripts/m65_propose.py": "00a525f7be96adc49fc696d0591c946becf281a1e80918fa855ae5ed987363ab",
    "scripts/m65_readability.py": "f34697305bf90a0412d821a92ecadb655cca2a6f6716be8433503c93c66639c6",
    "scripts/m65_search.py": "96c723d2128f60caa54d991e0d7a93a55cd69761ab7f4fc895ee531809d7a05a",
    "scripts/m65_source.py": "3801824603db5e1319eddcaf8f3c6b7aca63f7e7d726b804fde8ca0e29246720",
    "scripts/m65_stage2.py": "9fe7dd962d13a226e7cb641210ff34adb16756b0aab85a6d8b2ee7e150215e99",
    "scripts/m65_verify.py": "741ecbd2e5ac967e39e614ded1c42496347553f8d5a914498989f57937480704"
  },
  "binary_sha256": "b03406a050d026b7be1b4a635f83a63930a9cc44a6405f9afb76304d9c9a5a09",
  "null_binary_sha256": "4e117204fad682946c41636e78bb94f520a3db7e8b5a46c111fc0fe6cb1115fc",
  "source_sha256": "348f2e9cd52a19be33e603bfbfe6d4ac348732e6a23965d0f6946dcbf23fdefb",
  "domain": {
    "G17": 181521,
    "CT3": 181521,
    "G41": 181521,
    "CP9": 181521,
    "MV3": 181521,
    "SG24": 181521,
    "CS8": 181521,
    "SG6": 181521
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
  "solver": "Exhaustive full finite domain; independent reversed forward-deck enumeration shares frozen model tables.900 seconds per production/recount call,10000 legal key cap means INCOMPLETE. Unchanged917/953 A27v3 and T-only books11/84, descending4gram then numeric key; no crib, source lookup or prefix language pruning.",
  "lm_sha256": "80e170ca40f8420c3098cf767158461e2ac0fc6bc856ca96decd92b19a95f1db",
  "readability_sha256": "cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69",
  "success": "2/2 pilot or >=3/4 gate plants >=98% positional plaintext; every difference certified by a complete alternative legal key reencrypting all ciphertext exactly. Every recovered key reencrypts exactly; unique plaintext requires exact recovery. Every null zero legal keys. No caps. Pilot every null depth vector must have at least one shortened component (953 fresh-cohort correction).",
  "null_law": "Unchanged904/759 block-preserving null with detector spans and additional18 synthetic planted pairs/borders. Histograms,exact opening forks,no doubles,common block relabelling,nonidentity independently certified before search. Eye law uses detector only.",
  "seal": "All outputs across phase sealed before answer grading. Separate input and answer paths; same-executor procedural separation, no OS/human blinding claim.",
  "utc": "2026-11-03T06:18:11.114338+00:00",
  "before_generation": true
}
