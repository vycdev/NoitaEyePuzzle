# Step948 side-lane Tier1 rows

D1, D2 and D4 each passed all four fresh exact-recovery controls, but their single Eye runs and all twelve Eye-parent nulls returned zero legal keys. Label propagation passed 20 independent domain audits and six fault controls; joint status is ANCHOR_RUNNING, forecast is pending, and Stage G is SLOT_BUSY.

|Idea|Outcome|Evidence and scope|
|---|---|---|
|M62D1/D2/D4fullfiniteowner gates andEye|GATE_PASSES4/4each;EYE_EMPTY0keys each|Fresh books,sealed outputs,independent recounts;12nulls0keys;no broader exclusion|
|P874backward initial-label/Hall cuts|LPROP_SOUND;ANCHOR_RUNNING|20independent states,5historical fullkey controls,6faults;forecastpending|
|StageGqueue|SLOT_BUSY|Historical928held under937;L1R2pinverified;seeSTAGE_Greceipts|
