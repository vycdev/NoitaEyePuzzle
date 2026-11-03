# Step956 conditional single Eye runs

{
  "utc": "2026-11-03T02:41:30.863081+00:00",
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
  "eye_calls_each": 1,
  "control_nulls_each": 4,
  "control_seed": "956900000+4*j+i, j=frozen passing model index,i0..3",
  "control_rule": "Build and independently certify all4 before any Eye search for that geometry; search and independently recount all4; every null0keys or geometry NULL_ACCEPTS and no Eye search.",
  "packet": "results/c1k1_eye_run_20261102/generated/EYE_INPUT.json",
  "packet_sha256": "92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f",
  "solver": "Exact gate-frozen census, scorer, selection and caps; no partial/wrong opening/source lookup. Per-body depths from same census.",
  "family": {
    "before_any_new_null_or_eye": true,
    "calibration_nulls": 32,
    "calibration_seed": "956800000+100*g+i, frozen menu index g, i0..31",
    "changed_early": [
      "P27",
      "P30",
      "P41",
      "PS",
      "GA",
      "GB",
      "LI"
    ],
    "eye_access_stage5_only": true,
    "family_reading": "FAMILY_DEEPER iff power pilot passes AND at least3 gated CHANGES_EARLY primary upper-tail AND max-stat p<=.05; FAMILY_LIKE_NULLS otherwise. If power fails FAMILY_TOO_WEAK, all placements report-only. Ungated models no Eye access/placement, never counted. Gating selected solely on synthetic results.",
    "family_statistic": "T_eye=max_g(Eye_body5[g]-max(calibration32_body5[g])), over gated CHANGES_EARLY geometries only. T_i=max_g(heldout_i_body5[g]-max(calibration32_body5[g])). Add-one p=(1+count(T_i>=T_eye))/33. Top5% iff p<=.05; ties conservative. Same fixed calibration maxima for Eye and held-out pseudo-eyes.",
    "heldout_nulls": 32,
    "heldout_seed": "956850000+100*g+i; distinct from calibration, i0..31; row i is a synchronized pseudo-eye over all eligible geometries.",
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
    "null_builder": "Byte-preserved953/955 null904/759 builder and detector, no extra pairs for Eye parent; certify before search; no rerolls.",
    "packet": "results/c1k1_eye_run_20261102/generated/EYE_INPUT.json",
    "packet_sha256": "92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f",
    "power": {
      "books": [
        60,
        65,
        73,
        77
      ],
      "key_seed": "956110000+100*g+case",
      "null_seed": "956120000+1000*g+8*case+i",
      "nulls_per_plant": 8,
      "pass_family": "At least half of all8 frozen geometries pass (>=4); otherwise FAMILY_TOO_WEAK.",
      "pass_per_geometry": "Each of4 plant primary depths strictly above all8 respective matched null primary depths.",
      "plants_per_geometry": 4,
      "source_seed": "956100000+100*g+case"
    },
    "prior_exposure": "G1 body5=13 was selected after all-nine exposure953/955; this test is conditional on inherited opening/copy/histogram features and designer priors, not independent cipher SIGNAL. No new raw read unless cache missing.",
    "quantile": "95th percentile linear/type7; upper-tail iff Eye strictly greater. Report add-one(1+count(null>=eye))/33.",
    "statistic": "DEPTH955 exact maximum independent-body legal extendible physical prefix over WHOLE finite key domain; primary body5 zero-based; secondary sum of nine maxima. A27 parser is single-unit syntax.",
    "utc": "2026-11-03T02:24:14.726884+00:00"
  },
  "family_sha256": "3617966abff6c73c820d6b1e58f32f8d04c73a46168be6da1a7a2fc0a8abbf48",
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
  "stop": "Any legal Eye key, regardless of scorer, EYE_CANDIDATE; quote complete plaintext; stop all new research work.",
  "gate_receipt_sha256": "ab9560e3ba63c0888f0e290ac2a1b0ee9af3c27f23ad9ce4ac500d3ac6ce3f2a",
  "prior_exposure": "All-nine published geometry/opening/copy facts and prior953/955 depth used; no independent holdout claim.",
  "before_eye_access": true
}

This file and FAMILY_DEPTH.json must be committed and pushed before reading the authenticated933 cache. No earlier Eye runner is executed.
