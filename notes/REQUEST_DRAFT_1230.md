# REQUEST_DRAFT_1230 — unsubmitted

Lane 3 owns job submission. No job was submitted.

```json
{
  "owner": "lane3 jobline; nojobsubmitted",
  "requests": [
    {
      "calls": 2365,
      "cap_seconds": 60,
      "cases_receipt": {
        "bytes": 628457,
        "path": "results/s3cont_1230_20261109/RELEASE_MAIN1230.json",
        "sha256": "77edc3f3caf883278cf08fb748ae7e9ed92997fee27862334572ab75ad5974ff"
      },
      "qualification": "Same90minstage exhausted; anyextensionrequiresnewdirection. Alreadygradedpartialcaseoutputs are not retroactivelyregraded.",
      "selection": "caseswithstatusUNRUN_TIME_LIMIT",
      "stage": "RELEASE_MAIN_VALIDATION_REMAINDER",
      "status": "UNSUBMITTED"
    },
    {
      "calls": [
        "literal_fullgate_2",
        "literal_fullgate_3",
        "literal_fullgate_0_null",
        "literal_fullgate_1_null",
        "literal_fullgate_2_null",
        "literal_fullgate_3_null"
      ],
      "cap_seconds": 1800,
      "qualification": "PartialgateFAILunchanged. Futuregatecredit requiresfreshcases underanewfreeze; theseanswer-exposedunfinishedcalls canonlybe diagnostic. NoEyeauthorizationfroma partialgate.",
      "stage": "LITERAL_FULL1800_GATE_REMAINDER",
      "status": "UNSUBMITTED"
    }
  ],
  "status": "UNSUBMITTED",
  "utc": "2026-11-09T18:01:23.818479+00:00"
}
```
