# Root import note - October 10, 2026

Status: completed Tier1 receipts imported without experiment changes.

Git stores LF. The original files below used only CRLF, with no bare CR or
mixed endings. Restore exact pinned original bytes by replacing every Git LF
with CRLF. Generated files retain original manifest paths; the same basenames
were copied byte-identically under this directory and remain ignored.

| File | Original SHA-256 | Git LF SHA-256 |
| --- | --- | --- |
| INPUTS.json | `d3861f1a43c0270bd4d04384962ca3cd79cdff1fbd57f731b22d44294128beff` | `2ffc653ecb59131a5779157e5477910ff9a6f55adda55ea788e6517c6abc3283` |
| RESULT.json | `7013506301ace138baa784c01811a7b87007d0b8e77eeff739dd99a48bf892e4` | `f9b127942f6ceb4b795cb819ede959301aac1c298ca0ac3f53dbe88810182a3a` |
| KEY_TRIAL_ROWS.md | `7d3a79dc0f5c5636ccb572dd9e9c580ca096863ab727967c85ec553debecacbd` | `48effc03c29f3a9a32e7d772a7ce3696cc63761baebbda8ac39060daf5ced3fb` |
| WITNESS_APPLICABILITY.json | `62558915e1464a12ab860caf5df7e5c77952a26e60180e62e396cae8ac4763ed` | `d216aeef7b9bb9d19477ce0ccb7c591bb005fa090d40987b87ceda6e9681b201` |
