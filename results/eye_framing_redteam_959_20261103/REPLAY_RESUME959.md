# Administrative replay continuation release

C1 completed its single census and saved generated/replays/EYE_REPLAY_C1.json
and the sealed key file before a duplicate model keyword in report construction
raised TypeError. It has zero keys. The original freeze, code and output remain
unchanged. This new collector reads that completed C1 output, verifies its digest,
and invokes the original frozen solve function once for each still-unrun G1/BW.
No model, native code, decoder, domain, forecast, input, success rule or cap changes.
The continuation code is pushed before those two remaining Eye calls. It records
loaded_completed_output for C1. This is a report repair, not a second C1 search.
