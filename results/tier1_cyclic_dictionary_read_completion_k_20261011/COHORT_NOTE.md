# Cohort K fixed cyclic read completion

All210 existing constructions at baseline ordinals952..1161 were replayed once and manually read in35 six-key batches (1890 FULL/header16/carried-BODY outputs).0 coherent sustained Finnish/English passages.0 new family/key pairs or settings.

Source stayed byte-identical24833B raw=LF SHA2564023cdfcb03c651bd3376c97916b604067e18140345bb8a228988f5bb0bdc14a; saved transcript/output manifests are unchanged by receipt annotations.

All210 original count vectors match. Ordinary character-parsed full re-encryption1863/1890; ordinary carried-body re-encryption1890/1890. Numeric wire replay1890/1890 each.27 UNKNOWNs are initial decoded c0/header slots;0 body UNKNOWN.

remaining_global_unread_after_cohort=952 and exact_read_unread_ids are the complement of K inside the original1162-tuple baseline only. They do not assert those952 tuples are globally unread: other cohorts read them, and root reconciles combined coverage separately.

The original fixed reader emits historical0..48 regeneration metadata. INPUTS/RESULT now carry only receipt corrections to actual952..1162 range and complement semantics; no source/model/output change or rerun. Root combines ordinal/tuple receipts from other cohorts.

Run from the geometry worktree with root-repository set to the exact root checkout and a fresh, distinct K output directory. Mark commands must only follow actual reading.

```text
python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage prepare
python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage run --start 952 --stop 1162
python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage read --start 952 --stop 958
After actually reading every displayed FULL/header/BODY: python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage mark --start 952 --stop 958
python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage read --start 958 --stop 964
After actually reading every displayed FULL/header/BODY: python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage mark --start 958 --stop 964
python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage read --start 964 --stop 970
After actually reading every displayed FULL/header/BODY: python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage mark --start 964 --stop 970
python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage read --start 970 --stop 976
After actually reading every displayed FULL/header/BODY: python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage mark --start 970 --stop 976
python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage read --start 976 --stop 982
After actually reading every displayed FULL/header/BODY: python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage mark --start 976 --stop 982
python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage read --start 982 --stop 988
After actually reading every displayed FULL/header/BODY: python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage mark --start 982 --stop 988
python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage read --start 988 --stop 994
After actually reading every displayed FULL/header/BODY: python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage mark --start 988 --stop 994
python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage read --start 994 --stop 1000
After actually reading every displayed FULL/header/BODY: python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage mark --start 994 --stop 1000
python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage read --start 1000 --stop 1006
After actually reading every displayed FULL/header/BODY: python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage mark --start 1000 --stop 1006
python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage read --start 1006 --stop 1012
After actually reading every displayed FULL/header/BODY: python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage mark --start 1006 --stop 1012
python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage read --start 1012 --stop 1018
After actually reading every displayed FULL/header/BODY: python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage mark --start 1012 --stop 1018
python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage read --start 1018 --stop 1024
After actually reading every displayed FULL/header/BODY: python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage mark --start 1018 --stop 1024
python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage read --start 1024 --stop 1030
After actually reading every displayed FULL/header/BODY: python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage mark --start 1024 --stop 1030
python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage read --start 1030 --stop 1036
After actually reading every displayed FULL/header/BODY: python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage mark --start 1030 --stop 1036
python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage read --start 1036 --stop 1042
After actually reading every displayed FULL/header/BODY: python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage mark --start 1036 --stop 1042
python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage read --start 1042 --stop 1048
After actually reading every displayed FULL/header/BODY: python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage mark --start 1042 --stop 1048
python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage read --start 1048 --stop 1054
After actually reading every displayed FULL/header/BODY: python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage mark --start 1048 --stop 1054
python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage read --start 1054 --stop 1060
After actually reading every displayed FULL/header/BODY: python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage mark --start 1054 --stop 1060
python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage read --start 1060 --stop 1066
After actually reading every displayed FULL/header/BODY: python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage mark --start 1060 --stop 1066
python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage read --start 1066 --stop 1072
After actually reading every displayed FULL/header/BODY: python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage mark --start 1066 --stop 1072
python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage read --start 1072 --stop 1078
After actually reading every displayed FULL/header/BODY: python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage mark --start 1072 --stop 1078
python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage read --start 1078 --stop 1084
After actually reading every displayed FULL/header/BODY: python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage mark --start 1078 --stop 1084
python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage read --start 1084 --stop 1090
After actually reading every displayed FULL/header/BODY: python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage mark --start 1084 --stop 1090
python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage read --start 1090 --stop 1096
After actually reading every displayed FULL/header/BODY: python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage mark --start 1090 --stop 1096
python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage read --start 1096 --stop 1102
After actually reading every displayed FULL/header/BODY: python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage mark --start 1096 --stop 1102
python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage read --start 1102 --stop 1108
After actually reading every displayed FULL/header/BODY: python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage mark --start 1102 --stop 1108
python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage read --start 1108 --stop 1114
After actually reading every displayed FULL/header/BODY: python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage mark --start 1108 --stop 1114
python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage read --start 1114 --stop 1120
After actually reading every displayed FULL/header/BODY: python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage mark --start 1114 --stop 1120
python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage read --start 1120 --stop 1126
After actually reading every displayed FULL/header/BODY: python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage mark --start 1120 --stop 1126
python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage read --start 1126 --stop 1132
After actually reading every displayed FULL/header/BODY: python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage mark --start 1126 --stop 1132
python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage read --start 1132 --stop 1138
After actually reading every displayed FULL/header/BODY: python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage mark --start 1132 --stop 1138
python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage read --start 1138 --stop 1144
After actually reading every displayed FULL/header/BODY: python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage mark --start 1138 --stop 1144
python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage read --start 1144 --stop 1150
After actually reading every displayed FULL/header/BODY: python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage mark --start 1144 --stop 1150
python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage read --start 1150 --stop 1156
After actually reading every displayed FULL/header/BODY: python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage mark --start 1150 --stop 1156
python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage read --start 1156 --stop 1162
After actually reading every displayed FULL/header/BODY: python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage mark --start 1156 --stop 1162
python -X utf8 scripts/tier1_cyclic_dictionary_read_completion.py --root <root-repository> --out <fresh-cohort-K-directory> --stage finalize
```
