# Scope and portable regeneration

One K0002 KOLMISILMÄ rule, numeric_mixed83 initial deck. Fixed book is A-Z, a-z, 0-9, uppercase/lowercase Finnish extra letters, thirteen declared punctuation symbols, then SPACE.82 distinct characters. SPACE82 was deliberately selected from known ABA.

Emit nonhold r, swap0/r, reverse ORDER of equal-width-r tail packets, preserving internal order and short last packet. Inverse splits the transformed tail by reversed ORIGINAL packet lengths, reverses packets, undoes swap. A second width-r forward reversal is not generally inverse. Emitted card becomes hold0, previous held ends82, so A-B-A return is SPACE.

c0 decoded. Reset per original message;16 header events carry into suffix16 BODY. Rank0 INVALID_HALT, remainder STATE_UNKNOWN. LUMIKKI historical initial hold precludes this strict-halt full protocol;0 executions. K0002 all9 initial cards eligible. No alternate rule/key.

Known supplied-key controls precede Eye access; INPUTS pins execution source/helper AST/snapshot. Source unchanged after Eye. Every FULL/header16/BODY string read verbatim. Ordinary from-text full/carried-body checks separate from numerical rank replay. Negative applies only to this exact key/rule, no historic/Noita attribution or statistics.

Run from an integrated checkout, fresh output directory:

    python scripts/tier1_equal_packet_hold_deck.py --root . --out results/tier1_equal_packet_hold_deck_20261011 --stage prepare
    python scripts/tier1_equal_packet_hold_deck.py --root . --out results/tier1_equal_packet_hold_deck_20261011 --stage run
    python scripts/tier1_equal_packet_hold_deck.py --root . --out results/tier1_equal_packet_hold_deck_20261011 --stage read --ids east1 west1 east2 west2 east3 west3 east4 west4 east5
    python scripts/tier1_equal_packet_hold_deck.py --root . --out results/tier1_equal_packet_hold_deck_20261011 --stage mark --ids east1 west1 east2 west2 east3 west3 east4 west4 east5 --assessment "All9 full/header16/carried-body outputs read; no sustained coherent Finnish or English."
    python scripts/tier1_equal_packet_hold_deck.py --root . --out results/tier1_equal_packet_hold_deck_20261011 --stage finalize

For isolated regeneration use --root C:/Users/Vycto/Documents/GitHub/NoitaEyePuzzle and --out C:/Users/Vycto/.codex/worktrees/tier1-geometry-oct10/NoitaEyePuzzle/results/tier1_equal_packet_hold_deck_20261011. Manual mark only after actual reading. Python3 standard library, selected pure project AST only, no old CLI/main/transitive reads. Ignored generated artifacts size/SHA in RESULT.generated_manifest. LF pins preserve any BOM; this executed script has rawLF/ASCII and exactly one final LF.
