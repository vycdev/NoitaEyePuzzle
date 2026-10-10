# Endpoint-deck interpretation correction — October 10, 2026

Status: completed Tier 1 compatibility correction; original experiment unchanged.

The original 1,176 keyword rows/18,816 framed cases cannot be evidence against
general deck ciphers. Their fixed endpoint insertion and static thirty-rank
plaintext codebook were already incompatible with the observed repeats,
independent of every initial deck, keyword, rank order and thirty-rank palette.

After a card is emitted and moved to an endpoint, its distance from that
endpoint at its next occurrence equals the number of distinct other emitted
cards since its previous occurrence. This specializes the existing affine
rank theorem. Full messages force **59 distinct distances** over 474 repeated
events; body16 frames force **56** over 369 events. Both exceed 30, even before
the first-occurrence ranks are considered.

The [preflight receipt](../tier1_endpoint_deck_preflight_20261010/RESULT.json)
contains exact distance sets and representative positions. Sixteen synthetic
rank checks and 1,686 checks against the unchanged original helper agree.
Regenerate: `python scripts/tier1_endpoint_deck_preflight.py`.

Scope: fixed insertion at endpoint 0 or 82; one shared static injective
plaintext-to-rank codebook of at most 30 entries; original emission followed
by endpoint insertion; full/body16 reset at each message. No opcode that changes
the state/rank rule is assumed. Interior insertion, changing palettes, rank
masks, multi-character emissions and XGAK remain outside this statement.
All nine messages were already exposed; this is no fresh holdout or novelty
claim. No Tier2 protocol, independent review or research-map node was added.

The original INPUTS, RESULT, rows and generated outputs are preserved.
Subsequent Kalevala-key testing omitted this precluded slice; it did not add
parameters or more keys to try to rescue it.
