# Frozen independent census replays — step959

This release is committed and pushed before the replay program reads the rebuilt
Eye packet. Earlier packet reads were the explicitly authorized framing and null
checks, with no recovery/search calls. This freeze authorizes one new independent
replay each of933 C1,953 G1 and956 BW on that same authenticated packet.

Independent written specifications: M59 PROPOSALS.md C1 carry-register equation;
M63 PROPOSALS.json G1 digit-translation cycle walk;956 GEOMETRY_MENU.json BW.
No production decoder, chart table, census or scoring module is reused. Python
forward encoding/physical inverse and a new direct C++ census provide two routes.
C1 enumerates all6806 affine namings. A legal naming admits exactly18*27*27
internal keys because multiplication mod27 is bijective for each legal u; every
internal carry remains0..26. An impossible increment rejects all those keys.
All89,308,332 keys are paid. G1 enumerates850,750 keys. BW enumerates4,253,750.
The first output is subject to the same body reset, not discarded.

Two fresh synthetic full-size controls per model (seeds959300000+100*j+i)
must contain the exact planted key and full plaintext in the complete returned
legal set; direct physical decode and re-encryption must agree. These unranked
mechanical controls claim neither selected plaintext nor recovery-gate credit.
REPLAY_CONTROLS.json records all six passes and measured forecasts. Each replay
is admitted only if twice its maximum synthetic duration is<=1200 seconds;
individual hard cap1200 seconds, summed Stage3 machine cap2700 seconds, entire
step130 machine minutes/210 awake minutes. No score or language threshold can
create a key. All legal keys and their full texts, if any, must be emitted,
independently re-encrypted, quoted in full and labeled HOLD/EYE_CANDIDATE;
stop new work on any such key.

Require zero legal keys for agreement. Compare G1/BW all-key per-body maxima
with [8,8,8,10,8,13,8,8,8]. C1 has no recorded comparable body maxima; compare
all82 recorded within-body difference violation counts exactly. No earlier Eye
runner is invoked. Counts exclude only these fixed literal domains/framing.
