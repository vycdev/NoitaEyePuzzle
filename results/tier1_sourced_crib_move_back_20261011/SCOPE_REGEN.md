# Scope and portable regeneration

Existing fixed-depth-insertion-deck at depth82; new fixed83/crib-derived rotation restriction.

A=stableunique(LUMIKKI+P); Dbase=[index_P(x) for x in A]. D_rho[v]=Dbase[(v+rho)%83].

rho=(index_Dbase(c1)-index_P(crib[0]))%83; no free deck entries.

v=index_P(p); C=D[v]; remove card at v and append at position82. v=index_D(C); plaintext=P[v]; remove observed card and append at82.

c0 ignored metadata;c1 event0;header15 plaintext events;body c16 at text slot15 carries deck;full forward;common reset per original message.

After any event, adjacent ciphertext repeats iff the next plaintext rank is82. P[82] remains supported.

Repeated C at event t has v=82-number of distinct intervening cards since its latest occurrence. First occurrences UNKNOWN; arbitrary83! decks, no completion. Recency is continuous from c1, including header; body is the carried suffix, never a fresh reset.

Every complete attempt/key/earliest contradiction is in ignored ATTEMPTS.jsonl.gz; unchanged alphabet/source assumptions in CONFIG.json. Unsupported rows receive0 computation credit.

All partial displays remain COMPUTED_UNREAD/UNCLEAR for root execution readers. Initial deck scope83!,no completion,0 full-key/full-plaintext/read credit.

Known-key synthetic controls are implementation checks,not blind recovery. All9 Eye messages were already exposed. No scores,null,p-values,source fetch,private inputs,review or fitted recovery.

Use a fresh directory and the stopped source. Restore only exact INPUTS allowlisted files; original receipts untouched.

```text
python -X utf8 scripts/tier1_sourced_crib_move_back.py --input-root . --out results/tier1_sourced_crib_move_back_FRESH_REGEN --stage prepare
python -X utf8 scripts/tier1_sourced_crib_move_back.py --input-root . --out results/tier1_sourced_crib_move_back_FRESH_REGEN --stage run
python -X utf8 scripts/tier1_sourced_crib_move_back.py --input-root . --out results/tier1_sourced_crib_move_back_FRESH_REGEN --stage finalize
```

Full complete-key hit outputs,if any, must actually be displayed/read before finalize uses --inspected-hit-ids and --assessment. Partials are handed off unread without an assessment selector.
