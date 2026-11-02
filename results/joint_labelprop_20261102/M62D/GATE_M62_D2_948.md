# Frozen D2 owner gate,step948

{
  "kind": "GATE",
  "models": [
    "D1",
    "D2",
    "D4"
  ],
  "count": 4,
  "books": [
    1023,
    1024,
    1025,
    1026
  ],
  "source_seed": 948100000,
  "key_seed": 948110000,
  "null_seed": 948120000,
  "seeds_offset": "100*IDS.index(model)+i",
  "model_and_solver_files": {
    "scripts/m62d948_campaign.py": "58fdba04950f266567e9b0f1ac15d5c19c6bafa5b939e2beaf0897e047e1eb4e",
    "scripts/m62d948_common.py": "2bd9f157d7b861d753b54a0852711297407023718708e72d1df71e5b840de849",
    "scripts/m62d948_eye.py": "e7f7e4d510954a97c2dfd080973baf6237ad26c0d616b79f1ca000e6d7819d65",
    "scripts/m62d948_frame.py": "182c01aa5c64f0413cbaf141c273c72562535240052acb56a274f3b5ce707fc4",
    "scripts/m62d948_gate.py": "801ee30d030a3e1b5f806118bf984d406b4cb974aeff6992773e21212cc1bb4a",
    "scripts/m62d948_models.py": "6f46d8d452d16e0d3590d10536365325e1bd3ad0991662b299533d081d03d289",
    "scripts/m62d948_native.cpp": "16ffba7bc14fcd339516b6f20a274d709ec46fb1b269b751f7b5516960dbf2c4",
    "scripts/m62d948_null_detect.cpp": "3a7c2c62dc7c626ec26f8af905704779dce389f84d1723d6218f81800a4d2084",
    "scripts/m62d948_null_kernel.cpp": "8c839fda1df45b95fcb9128424f4b3a4e7b047c21d52cbc9b016c4731776a356",
    "scripts/m62d948_nulls.py": "0f244a858c2da61f5e5699db7923261b6ec19b07662a565c51fe0e6012c273e8",
    "scripts/m62d948_readability.py": "2cb864ff3da27c343b5f259646821bef74cc2073348beeb660bc63c2f8ca6f9a",
    "scripts/m62d948_search.py": "67b8d38d7a2d5714a1086a3075575933746f1c8789672e1165fbd1942b99076f",
    "scripts/m62d948_source.py": "0aa3f4db5b88fe4ee2c193674fb82359f453be6a71ced59c1adda6d8848afc50"
  },
  "binary_sha256": "767b965897e90f37445be68912d10f4ef1a342dcff8f24c18e90f2c2b13f1f5e",
  "null_binary_sha256": "2901cc8e932b96451b3aae16ffa8923f458a1ab43987823a43b627f15cd195ce",
  "lm_sha256": "80e170ca40f8420c3098cf767158461e2ac0fc6bc856ca96decd92b19a95f1db",
  "a27_v3_sha256": "cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69",
  "key_domain": 60507,
  "budget": "120 seconds/call;10000 legal candidate buffer;Stage1 total900 machine seconds including independent recounts and Eye calls",
  "source": "Unchanged945 final map-framed word windows,18 copied pairs and36 forks;freshPG1023/1024/1025/1026,disjoint from934-945 source receipts",
  "null": "Unchanged945 final gates:904/759 kernel,detector spans plus18planted synthetic spans and borders protected. Actual Eye nulls detector-only unchanged938/943.",
  "solver": "Unchanged945 model/full60507key census,A27v3 plus physical legality,T-only4gram descending,numeric key ties;independent full-domain direct reconstruction recount on every call",
  "success": "At least3/4 at>=98%(>=1007/1027),all residuals certified by exact reencryption under legal alternative keys;unique classes require exact;all4nulls no readable/admitted text;any cap fails;all24production outputs globally sealed before grading",
  "before_generation": true,
  "utc": "2026-11-02T22:53:17.009986+00:00"
}
