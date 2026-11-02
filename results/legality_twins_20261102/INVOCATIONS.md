# Original invocation details

Start UTC2026-11-02T07:59:25Z. `battery887.py` was run before any new packet.

The invariant generator imports experiment887.make and battery887.measure, then for i=0..31 generates make('invariance',['NAT','DOOR'][i%2],['SB3L','FSL'][(i//2)%2],i%2,i). A common83-face permutation is generated with random.Random(seed('rename',i)).shuffle(range83). Every one of60 features must agree before/after to1e-8. Save original packet/key/permutation to generated/invariance_packets.jsonl and INVARIANCE.json.

The positive check uses control887.evaluate('positive') and requires all pooled/SB3L/FSL point AUCs>=.80. The diagnostic cProfile run makes8 additional packets: make('invariance','DOOR','SB3L',i%2,64+i), i=0..7. These rows were discarded, never pooled.

No runtime patch changes a historical dependency. Task-owned source887 wraps the historical import's unused EYE_GAPS read with synthetic all12 values after the initial exposure was discovered; see disclosure. Existing historical source data, keys and row logs are read-only.
