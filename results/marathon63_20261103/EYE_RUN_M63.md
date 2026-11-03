# Marathon63 single Eye-run release

{
  "before_eye_access": true,
  "models": [
    "D1",
    "G1",
    "V1",
    "G2",
    "D2"
  ],
  "rows": [
    {
      "model": "D1",
      "null_seeds": [
        953900000,
        953900001,
        953900002,
        953900003
      ]
    },
    {
      "model": "G1",
      "null_seeds": [
        953900004,
        953900005,
        953900006,
        953900007
      ]
    },
    {
      "model": "V1",
      "null_seeds": [
        953900008,
        953900009,
        953900010,
        953900011
      ]
    },
    {
      "model": "G2",
      "null_seeds": [
        953900012,
        953900013,
        953900014,
        953900015
      ]
    },
    {
      "model": "D2",
      "null_seeds": [
        953900016,
        953900017,
        953900018,
        953900019
      ]
    }
  ],
  "files": {
    "scripts/m63_build.py": "efb84ca8db5ab69bc6b270d616445458872aa04483a60c312ade4c4830cf4a78",
    "scripts/m63_campaign.py": "b62ea0f9eda778f0d7063f26c0531bacead78a2925ac215a65773df38e370b7e",
    "scripts/m63_common.py": "52d851a9ed8b075a013635dd67668d90cc9413ed018ebd49053927eb63557b41",
    "scripts/m63_eye.py": "5659eccbace75303ca0a4aa54a59301c37ff3bcd21e167cae9cf6f0f504c0bb8",
    "scripts/m63_hardfacts.py": "aefcc213a259e18fed9e03b1e5ff746719c4f145ad5744475a754a22e1f6bf9a",
    "scripts/m63_independent.py": "4adfd8dd91638ede7a5fc31ff2bc4b6a9d1f4ebbdf0adc8645a79e87f3ef8775",
    "scripts/m63_models.py": "76df2cb00aafff163944f2d53311ab522d731908d5359b6b43cc073e838c2833",
    "scripts/m63_native.cpp": "f7af4f57e84384608a5502cc2f840afe64ee8a0701e6efab9a9c82304bb85759",
    "scripts/m63_null_detect.cpp": "3a7c2c62dc7c626ec26f8af905704779dce389f84d1723d6218f81800a4d2084",
    "scripts/m63_null_kernel.cpp": "8c839fda1df45b95fcb9128424f4b3a4e7b047c21d52cbc9b016c4731776a356",
    "scripts/m63_nulls.py": "53a5ec06a841123652acac3049244ac4f31eb6bab7867ab269f7d5c19cfd56d5",
    "scripts/m63_readability.py": "915a343e9e353eed4da45ccf455ce8a9260a6b41c2bd8e4de8f3e146c7afbe91",
    "scripts/m63_search.py": "9f6463461db03513f81b711247ce173f35570b15c904e97201f6ee0ee7ccb86f",
    "scripts/m63_setup.py": "421d77d41fe5350e09ef1150589693a40c8583acb1ad084ad648af4810bee21e",
    "scripts/m63_source.py": "8180cf782453dc7080ac424118d2ee31817c1301e998b5ff44aafd8587e762e3"
  },
  "gate_freeze_sha256": "b67b4b34c4b052be6a150c82e2a3477de0f482eb29b1fad589e00d6c1bbc8a42",
  "gate_results_sha256": "5e3cbf2a092e9a19d8455621493780ce0417682fe24db3d587be225c50d4cc50",
  "gate_recounts_sha256": "06cb1c80e68ab6dc2cfafd39626270b865c2bfc4766326f0561d602c50ac8286",
  "gate_certificates_sha256": "78159e637167543223bb53ec105fe787dc4e1b36f1a1f60244fce80acf09d465",
  "binary_sha256": "6906bc403d711af59356436025fc9dc7f7ae862816aa5436f191083c685fb66d",
  "null_binary_sha256": "d325865e8059494c27264bf99e1f24f46b6d9d17ebd07bb0c999879d05d532bc",
  "framed_array_expected_sha256": "92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f",
  "raw_expected_sha256": "b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08",
  "utc": "2026-11-03T01:17:17.460844+00:00",
  "budget": "Unchanged120s production+120s independent recount per call;130 total machine minutes,3.5awake hours. One serial numerical worker.",
  "settings": "Exactly the gate models, key domains, reset/continuous/body-rate/token/glyph settings, selection, A27v3 and success/legality checks. One shared933 raw read; one complete Eye search per passing model after four certified and empty matched Eye-parent nulls. No rerun after caps or readable output.",
  "prior_information": "Known nine lengths,83 labels,no adjacent repeats,36 shared opening forks and18 shifted isomorph blocks informed proposals/framing. All nine bodies are previously exposed; no fresh-message9 evidence claimed.",
  "unexamined_prediction": "Whether any legal key and admitted language exists in each frozen complete finite model domain on the Eye packet; per-body maximum legal prefix compared with four map-preserving Eye-parent nulls."
}

This protocol and EYE_FREEZE.json must be committed and pushed before raw Eye access. No Stage0–4 code reads raw Eye input. Stop further scientific work if any admitted Eye output reads as language; record every admitted key and full text with the release commit. A cap or failed null control never counts as EYE_EMPTY.
