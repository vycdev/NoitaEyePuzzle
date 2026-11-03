# Frozen A30 D2 owner gate,step954

{
  "kind": "GATE",
  "models": [
    "D1",
    "D2",
    "D4"
  ],
  "books": [
    10480,
    13164,
    11295,
    13173
  ],
  "files": {
    "scripts/m62a30954_common.py": "a8bb6b1c68137eef10ef3f99c6cb9dbd9e1b21cd394284b81f2fa63232a6c4ad",
    "scripts/m62a30954_frame.py": "d71b34e790a8e907db3a47ac2739092017e6950a2f8ca098e629b6b4d10bf8ac",
    "scripts/m62a30954_models.py": "4f1977394199c6ac594b6394b9957cdbe682e07c861256018f5a2d2e14be5a7a",
    "scripts/m62a30954_native.cpp": "4541b7618d4d46a03f88e00c6e63a8aa98de0dd9d608902b7aec7c58b8bc7e97",
    "scripts/m62a30954_nulls.py": "8c682bd2eee677d05d6a1e5bf7ad01b98b85cf8d99d7b6f0251891348ab32b55",
    "scripts/m62a30954_run.py": "ebc09938e06bc535bb5c1b5a21ced3e9a28c888e305f898aeff87637067471c4",
    "scripts/m62a30954_search.py": "26716f7b337e633508bb2953ccedf536eb373f9219f038fd6daa5e191ede895f",
    "scripts/m62a30954_source.py": "0c1ed3502a1228d4fa8b114581a6eb0ce16c786bcd12fe5f61ef320bebafcb4a"
  },
  "runtime_files": {
    "results/m62_a30_20261103/generated/census954.dylib": "255a1216228700b0c42334d2bc0f144617e7d5c77e972a32158d6ed7b55878d7",
    "results/m62_a30_20261103/generated/null904.dylib": "1e99531db5792f31bb3176a71fe86c1139e2bdde32a0d8f035b5c7b22541b2bd",
    "results/m62_a30_20261103/generated/books/text10480.txt": "872a1a1cdbcdf06a698156f2a7f79834f5ae2de69279e894715ccd477a7967a3",
    "results/m62_a30_20261103/generated/books/text13164.txt": "8a2aeac33c767817cee6c1f30e75371cc46225246fb89ccc61c144e62eec0422",
    "results/m62_a30_20261103/generated/books/text11295.txt": "a40af7ec55a35268e746731f6e8a12f99b9b9bd0db9e65a5952c34daa6db7ab7",
    "results/m62_a30_20261103/generated/books/text13173.txt": "41bef57c9227ed87fe334eb32b7aee8919c339b990f858134b9880699251b893"
  },
  "configuration": {
    "key_seed": 954210000,
    "null_seed": 954220000,
    "nulls": 4,
    "offset": "100*model_index+i",
    "plants": 4,
    "source_seed": 954200000,
    "success": ">=3/4plants at>=1007/1027 for EVERY legal text; all residuals certified by exact independent reencryption; unique text class requires exact; all4nulls0legal; any cap fails"
  },
  "ports_sha256": "6f63bbe6bc8e109676c2d2ec5391fe9d942c0548c5e6c9d4318a09ff019e8d57",
  "sources_sha256": "3b6314d7c5d7c9d33278bfbc5ceb0c3e3a469a65ba2f90835a8328679f16996a",
  "legality_only": true,
  "all_outputs_seal_before_grading": true,
  "no_cases_generated": true
}
