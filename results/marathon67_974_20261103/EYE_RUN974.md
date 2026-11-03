# Marathon67 one-shot Eye contract

{
  "quality_receipts": {
    "ENGINE_CHECK.json": "e0ca4e16f3b39068e6fd355a748ecad27033a3f0f30cf2a7428b9c6076d186cd",
    "DEPTH_CONTROL.json": "b02b2b0522bfb2e383da4f172951d6e5cf7fd43027cfdcf6f8358d17e0b9d7ea",
    "RECOUNT_CONTROL.json": "2a779d06706fbd1c11e95804de9a3182e076ef192f06e8f5a2ffeda2827b25de",
    "DEPTH_RECOUNT_CONTROL.json": "0bfd72de96f81d8a299c6773dde432f5129b8dfb5a01dd6e5482179a229fca49",
    "GEOMETRY_CONTROL.json": "d5448f1fd573d80a8acbf0e484976f75ca483c7e4987686ba2f15f45e0dbc5aa",
    "PRE_GATE_AUDIT.json": "69853f48ab89078b5e5c45a2c1e81614a42deb2a274a09a58b3a82f0276a9540"
  },
  "models": [
    "FY",
    "CT",
    "JS",
    "DW",
    "RF",
    "DG",
    "KF",
    "RS"
  ],
  "order": "cheapest pilotforecast first",
  "j": "index in this frozen model order",
  "engine_sha256": "1bedf418d91ae541ccee1169a68289943895dc713bb4a55881c63901491b3250",
  "wordlist_sha256": "c4644828a2d1c8d6625e8fcf8b5565d6a3d3b13a6ee08402f14d12f2db9d1c3f",
  "gates_sha256": "076a09b06492460c8aaf5449efc33d9f6720fbb38de358e9c6c806256010cd60",
  "pilot_sha256": "487bd17da0cc608c1ce44b94ff49f3e47b15f611061044d60a5203f6783f8cc9",
  "files": {
    "scripts/m67_974_eye.py": "ee7b1f6d8f5f92b65560a88f17aca57892b6f99a7de3fb252f5d7c1d1dee52c5",
    "scripts/m67_974_campaign.py": "d4d3401f319019cd6a74f73e6c519ed1d21558024d1c68642570b5ea1f0453ee",
    "scripts/m67_974_depth.py": "e775645d64d6795a446bfde1c946c3491cfe9bb15681efcbe7886d9f92ce55e6",
    "scripts/m67_974_depth.cpp": "874b7c24afbedb22da1110260aefd14e1ebcf904bba7a99dc8f9bd6f7ad5952f",
    "scripts/m67_974_independent.py": "09774c83ee960d638b9c4db263c3aef7c47d9f3560178b098f5dbdcbce08d66a"
  },
  "packet_path": "/Users/vycdev/code/NoitaEyePuzzle/results/a27_eye_run_957_20261103/generated/EYE_INPUT.json",
  "packet_sha256": "92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f",
  "joint_cap_seconds": 240,
  "controls": "974900000+4j+i,i0..3; exhaustive0legal required before parent",
  "reports": "974910000+100j+i,i0..19; separate20 report-only nulls",
  "report_depth_cap_seconds": 90,
  "report_depth_source_sha256": "b02b2b0522bfb2e383da4f172951d6e5cf7fd43027cfdcf6f8358d17e0b9d7ea",
  "report_only": true,
  "one_joint_eye_call_per_model": true,
  "no_new_eye_after_awake_seconds": 10800,
  "max_forecast_parent_plus4null_seconds": 1500,
  "forecasts": {
    "FY": 117.32336688008218,
    "CT": 158.49677437505306,
    "JS": 160.22867437506648,
    "DW": 161.0247393749887,
    "RF": 163.98740062493744,
    "DG": 165.8112218700262,
    "KF": 176.43794749503286,
    "RS": 185.54811375008285
  },
  "stop": "Any legal parentkey => EYE_CANDIDATE; physical reencryption, quote every distinct full text verbatim, stop other parentcalls. No interpretation.",
  "prior_exposure": "Allnine structural facts and M66depths alreadyknown; no held-out claim. Only local finite prior membership is tested; no language ranking.",
  "null_first": true,
  "before_eye_packet_read": true,
  "utc": "2026-11-03T12:08:07.958821+00:00"
}
