# Frozen conditional one Eye run per gated alphabet

```json
{
  "step": 1002,
  "arms": [
    {
      "A": 27,
      "D1": 1000,
      "D2": 100,
      "admission": "POWER_READY",
      "composition": {
        "KAL_EN:R0": 1000
      },
      "historical_1000_included": true,
      "menu_sha256": "d909f049d45a5b3796c4ac0e93275171b5b65231f93d69aae3deb1d1b9315d71",
      "model": "M61_A4",
      "order": "A27 historical block first, then proposal/R1,R2 round robin; canonical tier and positions inside cell",
      "real": 1000,
      "required_decoys": 100,
      "reserved_sha256": "4ccbdc569909451a6b095a452335ab54e8d998fa80b9d66f910f8b1ef2d26d97",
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
      "decoy_mode": "D1_D2"
    }
  ],
  "model": "M61_A4",
  "alphabets": {
    "30": "abcdefghijklmnopqrstuvwxyzäöå ",
    "27": "abcdefghijklmnopqrstuvwxyz "
  },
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
  "unknowns": "Entire keyword domain: A27 729 or A30 900, x/k in0..A-1, trailingcoordinates0; one fullyfree bijective83-cardnaming shared by nine reset bodies.",
  "framing": "Authenticated933packet c1onward, c0excluded; lengths98,102,117,101,136,123,118,119,113. No extra header/marker trim or alternate frame. Allnine body resets use the same key.",
  "timing": "Emit at reader3a forA27 or floor(83a/30)forA30, then apply the pinned keyword-dependent pull permutation. No altered action law or orthography.",
  "call_cap_seconds": 60,
  "witness_limit": 1000,
  "selection": "Lexicographically smallest numeric(keyword,naming)among complete physical witnesses emitted within60native seconds, across every real entry. Positive census cap does not invalidate an emitted verified selected recovery. No LM or plausibility threshold.",
  "acceptance": "A legal complete key must decode every ciphertext value and independently re-encrypt all9bodies exactly. Owner gate requires >=3of4 recoveries with>=1007of1027correctcharacters (>=98%); every residual certified ciphertext-equivalent by both planted and recovered complete legal keys reencrypting all1027values. Uniqueplaintext needs exacttext. Every wrongreal, decoy and null call must exhaust empty; any controlkey or cap prevents arm credit. No-witness plant cap is failure for recovery and UNKNOWN for absence, never rejection.",
  "source_books": [
    {
      "A": 27,
      "book": 41302,
      "characters": 222792,
      "collapsed_sha256": "65e687d74fa134e58dbc9eb61becc139f3b5ef5841705ae1e90e2eef3ac2335d",
      "licence": "Public domain USA, Project Gutenberg source footer",
      "normalized_sha256": "788138ad69e8a5d30b1895bea739410f1352001a50cebe09d63700d893341645",
      "plant_characters": 222792,
      "plant_representation": "R0",
      "plant_text_sha256": "788138ad69e8a5d30b1895bea739410f1352001a50cebe09d63700d893341645",
      "raw_sha256": "14fd10597b1b0d50a700f86c2dcccc7a345c559d113a81295d5da3295df21835",
      "title": "The Letters of Her Mother to Elizabeth",
      "url": "https://www.gutenberg.org/cache/epub/41302/pg41302.txt"
    },
    {
      "A": 27,
      "book": 41303,
      "characters": 263730,
      "collapsed_sha256": "d7c40f9165cc068f195fb6cdacf3f4f24141ab59517a44a6a201b82751bc27d4",
      "licence": "Public domain USA, Project Gutenberg source footer",
      "normalized_sha256": "836cf1b8a4ffb579663dac28a317d2a61c31910cf821bc85104aba907e7d1a9f",
      "plant_characters": 263730,
      "plant_representation": "R0",
      "plant_text_sha256": "836cf1b8a4ffb579663dac28a317d2a61c31910cf821bc85104aba907e7d1a9f",
      "raw_sha256": "e2838a74fbfe7a6f13afee36b779890c20c7eb48d58f7c624175959c730f3801",
      "title": "A Ladder of Swords: A Tale of Love, Laughter and Tears",
      "url": "https://www.gutenberg.org/cache/epub/41303/pg41303.txt"
    },
    {
      "A": 27,
      "book": 41304,
      "characters": 619344,
      "collapsed_sha256": "6b8d3151d438c3139402fab82042ac53c9f0523d8108f6d5f85bf01c1cf6dda2",
      "licence": "Public domain USA, Project Gutenberg source footer",
      "normalized_sha256": "b3598d22c9bb07d58a021f4f65d4e2dafe94b7f7a6bd237d0cdbd45d40eb3c81",
      "plant_characters": 619344,
      "plant_representation": "R0",
      "plant_text_sha256": "b3598d22c9bb07d58a021f4f65d4e2dafe94b7f7a6bd237d0cdbd45d40eb3c81",
      "raw_sha256": "181f8bd86c883759c4b0994572efaf84c8279c50073bac741c2942b934a4108d",
      "title": "The Mother of Parliaments",
      "url": "https://www.gutenberg.org/cache/epub/41304/pg41304.txt"
    },
    {
      "A": 27,
      "book": 41309,
      "characters": 244534,
      "collapsed_sha256": "b4dc2cd9c32791c4a065d00bc08a2e1f95e13f7d24978c2fdaa7577020239ad1",
      "licence": "Public domain USA, Project Gutenberg source footer",
      "normalized_sha256": "e64c2e4028a5b518eff0ad9e16772ba260832664b8b930aeeab028256837cbc5",
      "plant_characters": 244534,
      "plant_representation": "R0",
      "plant_text_sha256": "e64c2e4028a5b518eff0ad9e16772ba260832664b8b930aeeab028256837cbc5",
      "raw_sha256": "f3ea7dd300c6a0e63b4b138e019f889ab1ff5a2dab0a5f20f06920db174cf154",
      "title": "Love Letters of Nathaniel Hawthorne, Volume 1 (of 2)",
      "url": "https://www.gutenberg.org/cache/epub/41309/pg41309.txt"
    }
  ],
  "synthetic_source": "Fresh pinned books: A27 R0 and A30 R2 letters-only throughout, matching each admitted real menu representation; 991/993 conditioned public-window source, exact36openingforks and18copied34-character passages. Window/copy/fork seams disclosed, not nine continuous natural documents. No answer or source offsets reach the solver.",
  "gate_menus": "For each fresh plant replace one seeded real-menu position with its hidden complete188-character truth. Full same-size union plus its complete D1 relabelling controls (unless prequalifiedD2only) and fixednaturalD2pool. Derive D1using originalseedlaw after replacement. Four full plant sweeps and four full matchednullsweeps peralphabet. No shortened gate menu.",
  "seeds": {
    "power": "1002200000+10000*A+i; keyword/naming seed+10000",
    "gate_source": "1002300000+10000*A+i; keyword/namingseed+10000",
    "gate_hidden": "1002400000+10000*A+i",
    "gate_null": "1002500000+10000*A+i",
    "D1": "1002100000+10000*A+entryindex, incrementonlyfor exactalias",
    "eye_null": "1002900000+4*j+i, j=0forA27,1forA30,i=0..3"
  },
  "null_law": "Pinned959 independent detector/certificate with unchanged981/904/759kernel: perbodyhistograms; fixedopening/forks and detectorblockborders; commonpermutation on all detectedisomorphspans; nodoubles; >=30totalchanges and >=10%unprotectedchanges; full83labels. Syntheticparents additionally protect18plantedcopypairs/borders. Eyeparents detectoronly. No replacementseed or repairednull.",
  "seals": "Generate all4plants/4matchednulls peradmittedalphabet after this pushedfreeze. Seal input/answer hashes before solving and ALLgateoutputs before evaluatoranswerread. Same-executorproceduralseparation,notOSblindness. No regrade/retry after failedgate.",
  "eye_rule": "After >=3/4ownerpass and closeoutfreshnessaudit, fourcertifiedEye-parentnulls FIRST, eachover entirefrozenreal+D1+D2menu. Then ONE actualEyesweep perpassingalphabet over samefrozenunion. A27includesall1000historicalEnglishKalevalaR0entrieswithD1. StopALLremainingruns immediately on ANYlegalnull,decoy orrealEye key; independentlyreencrypt and recordcompleteverbatimdecodedtext, neverclaimsolved. Null/decoyhit meansEYE_LOOSE; realhitEYE_CANDIDATE; zeroexhaustivecompletecallsEYE_EMPTY; anycap/uncoveredEYE_PARTIAL.",
  "eye_packet_pin": {
    "hash_only": true,
    "parsed": false,
    "path": "/Users/vycdev/code/NoitaEyePuzzle-lane2/results/c1k1_eye_run_20261102/generated/EYE_INPUT.json",
    "sha256": "92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f"
  },
  "no_eye_fitting_beyond_frozen_menu": true,
  "scripts": {
    "scripts/m72_1002_campaign.py": "a5969a3b6edf59802184bc24b814404a9e92034ba3f91a509ca875cb1e3e9496",
    "scripts/m72_1002_common.py": "3b9f660d1dd89abcdc99e7c62c1e2457fba49430a06921b33ef3e15a0f12b9e3",
    "scripts/m72_1002_counts.py": "162582d03443e798f82dfacdff2fe692f30252b63374d5daa3a1a5ca9e7b0405",
    "scripts/m72_1002_extract.py": "6e330bfe560a0226aec9539f3b85b4d5b50f03e8dc35aa20b0eea7f40848fb1a",
    "scripts/m72_1002_freeze.py": "4b206bd8cabde04feaf117646c3f841f4a1119a85d9315eb835d161d86f445be",
    "scripts/m72_1002_freshness.py": "2679af97566355ce22e24f927d7625fcaaae07703438107d5fb28262486208f1",
    "scripts/m72_1002_menus.py": "9c24911830eede75a9a4d33b5d69e85e2adbb91f2be89932677405adecc4adff",
    "scripts/m72_1002_models.py": "856246734485228f1d4e71d65a3ad66f52ed67bd2ae4c57f3e006fa99eb7a3ba",
    "scripts/m72_1002_nulls.py": "a65d2df719d002e842dd7f0e5dd3a2a02d2ed70280b4711c4b4b0c5661ee372a",
    "scripts/m72_1002_physical.py": "042b7b7c9cff8a3d0402ae28300fd30df1a3db5f04d90b2e410b925ba55c5e41",
    "scripts/m72_1002_pins.py": "255e3217c2401044ac42e7204b38356b1d74055ef1976bd79f5c88ff168c7d73",
    "scripts/m72_1002_plants.py": "abea50ea2c56d2c7bded0f66bbc00abd7474ec318742e4f243caf4bc1c33ea54",
    "scripts/m72_1002_recount.py": "bf87b750fd747558275a442d62781c8661bb0dcb48f48792a67bcf1ef17cfe49",
    "scripts/m72_1002_search.py": "c1114cea10868aadcf89ff9e7478e4bd4840b872da592c1e4c9a7b4b5d02a347",
    "scripts/m72_1002_sourceplant.py": "6ab8acf56dc9d8e3e309c278af5455e495088eb463c059c0f9393912d094325f",
    "scripts/m72_1002_sources.py": "1e8800aaef56d42c9f04082701cf745316359633dafe1029dfe5e5f9e014f186",
    "scripts/m72_1002_tree.py": "cfb5245cb0e474ff0acba385395f8c3737c3cc6b2ad58485f5f6804883524d98",
    "scripts/m72_1002_tree_recount.py": "426b9816ae500d14242a923886522837b8ead9e5be634238556d0fd5a8dd88ea"
  },
  "build": {
    "files": {
      "results/marathon72_1002_20261104/generated/engine27": "ef17bfaaa3f6ef5f16765cbe40ea5b9e0894ec3bb6072aac0f04689adc17b804",
      "results/marathon72_1002_20261104/generated/engine30": "88b84a8d38e6fe1da4343ec6359300b6a89e7f91505f0196639385f7287c082c",
      "results/marathon72_1002_20261104/generated/null1002.dylib": "a0c12e8fa7ca1a87da97756e3ec391f4262384685e11b5f1f6cb39f0b6a21b4c",
      "results/marathon72_1002_20261104/generated/tables/M61_A1.actions": "f1692898789c50ead163595be6e7b8f37003c0caaa7b0434f2037a08eba431c1",
      "results/marathon72_1002_20261104/generated/tables/M61_A1_A27.actions": "f425fd3ac6f01c0a0d269bd1b8cb520ba5dcb195d7db276d3d405fb6de7d9a08",
      "results/marathon72_1002_20261104/generated/tables/M61_A4.actions": "ba1da87b3fc157f9a686cb42675c28ba1cc1f4f707ab79d6d247939c52abc9f0",
      "results/marathon72_1002_20261104/generated/tables/M61_A4_A27.actions": "9df03d0cdd31a1a15722ddf5a24e7bd8c081f99ab08e05b29d424e6cf3ed7824"
    }
  },
  "menu_sha256": "1e502ca07359df12083100168ee5e5a9135a6a811b1a38dd293304ffb80ebdaf",
  "power_sha256": "0eff8f82e34105788001f0f6efc25b8975c830136bd8930bb575d98846996868",
  "rules_sha256": "11b3a8660d459194a365036b0c6e3daf912ba84448219ec25d9196926efb9d9a",
  "budget": "240awake minutes and200conservative serialmachine minutes from05:35:53UTC; stage targets95/155/210/230awake minutes; checkclockbeforeeachstage, no newcallunless60s+300scloseoutfits bothglobalcaps. Oneworkerthread; allwritesrepo-local; read-onlylongjobstatus only.",
  "fallback": "Only if noA4armgates or allentries too short: separatelyfreeze A1/A30at211letters with freshfourplantowner gate beforeanyEyeaccess. No A4gate carries to fallback."
}
```
