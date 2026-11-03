# Frozen Marathon66 one-shot Eye authorization

{
  "models": [
    "CL",
    "PR",
    "GC",
    "JO",
    "ST",
    "HR",
    "BS",
    "RI"
  ],
  "domain": [
    28,
    28,
    27,
    27,
    27,
    27,
    27
  ],
  "runner": "scripts/m66_968_campaign.py eye_run",
  "runner_sha256": "7538f039354f443202a0c27efadbd8f7302c6fff00b5b5414bc1bfd8bf829f5d",
  "engine_sha256": "959e97f0b4dd13ce99a7ec20951bf746ef93d458b35292a314c8d1cc76865385",
  "gate_pins": {
    "CL": "e53b0cab860018ee58710f2baa52e0890ca162c490c23719184428513716da16",
    "PR": "454d96162dcc25714d58678b603fcebd51d768bf0c56c945a4e7016c5f066968",
    "GC": "af64241d6587a1b1ce1970d151bf16802295c6e08477ab49cf4ee3540e7ca645",
    "JO": "091f674af73f89db16aaca333b05c24544502b3ce580873b00488e8663abbf65",
    "ST": "88e488239a9d6e377168418c5c52832b807879ff84be90230fc824a20805e1c3",
    "HR": "bcca6c051584d76492129585a9454f02ec720c5979fcb75a720e8830fe4985e9",
    "BS": "282dfb8854cf015eccd8fc161777a94dc12322b290cebdd1ba4f79a26a441652",
    "RI": "b245c5e609b43d01f0390fe086814ec7038fcf2a4350a1a28775a0d8bedd09bf"
  },
  "packet_path": "results/a27_eye_run_957_20261103/generated/EYE_INPUT.json",
  "packet_sha256": "92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f",
  "controls": "968900000+4j+i,i0..3;j in listed pass order",
  "reports": "968910000+100j+i,i0..15",
  "joint_cap_seconds": 600,
  "stage4_cap_seconds": 2400,
  "cap_rule": "Each call capped by the smaller of its stated limit and remaining2400second stage budget minus5second closeout margin; any incomplete result is UNKNOWN.",
  "depth_batch_cap_seconds": 60,
  "depth_batch": "One exact shared-prefix batch perbody over parent+20certifiednulls; cap is UNKNOWN, never empty. Reports only, no selection.",
  "depth_source_sha256": "99f6bc15c0d52b27264aee1bb1de283c8ba8e4ef7cedefbe01628d9fad41d01e",
  "stop": "Any parent legal key is EYE_CANDIDATE; quote all full texts and independent reencryption, promote Tier2, stop remaining searches",
  "null_first": true,
  "one_shot": true,
  "utc": "2026-11-03T09:47:07.259910+00:00",
  "before_eye_access": true
}
