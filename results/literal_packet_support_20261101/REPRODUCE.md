# Reproduce the explicit-packet study

Python 3.12 and z3-solver are the only nonstandard runtime dependency (Z3 is
already in the owner's venv). No package was installed, no source downloaded,
and no seed/PRNG is used. `boot754.py` is byte-identical to step809's unchanged754
bootstrap, SHA256 f2d7c83994c15543281d69e5360696205134c62d936f5522d860cc81da6c65d8.
Run from the repository with non-login pipes. All libraries use one thread.

The committed literal PACKETS.json, FIXTURES.json and DOMAIN.json suffice for
the science; there is no historical parameter-input prerequisite. reader812.py
is the optional authenticated generator-order extraction, confined to source,
tree and lcp in the exact named historical module. Do not import that module.

The exact commands used, with prefix
`/Users/vycdev/eyeloop/venv/bin/python -I -S -B results/literal_packet_support_20261101/boot754.py`,
were:

1. `results/literal_packet_support_20261101/launch812.py interrupt`
2. `results/literal_packet_support_20261101/launch812.py reader reader812.py`
3. `results/literal_packet_support_20261101/launch812.py recipes recipes812.py`
4. `results/literal_packet_support_20261101/launch812.py seal seal812.py`
5. `results/literal_packet_support_20261101/launch812.py pilot study812.py pilot`
6. `results/literal_packet_support_20261101/launch812.py full study812.py full`
7. `results/literal_packet_support_20261101/launch812.py rebuild rebuild812.py`

The initial implementation of step 7 failed the already-planned pretty-JSON
byte comparison: semantic JSON and rendered bytes matched, insertion ordering
in the rebuilder differed. `attempt1/` preserves every initial sealed file and
its numerical receipts. `generated/attempt1/` preserves initial witness bulk.
archive812.py preserved those files before a one-line serialization repair;
ATTEMPTS.json records it. No packet, domain, theorem, member, witness checker or
control recipe changed. The seal script was updated to declare prior outcomes.

The final resealed cycle repeated pilot, full and rebuild, with controller tags
reseal, pilot2, full2 and rebuild2. All pass. The full and rebuilt report hashes
match the initial semantic report. There is no claim of outcome blindness on
the repeated cycle. Initial controls remain prospective, but final execution
credit comes from the repeated entire suite. No late control was added.

To regenerate final science in an empty owned output directory, copy the current
contract/packets/fixtures/domain/plans and Python implementations there, retaining
the repository-relative directory depth expected by boot754. Make generated/tmp
and generated/cache there. Run the seal, pilot, full and rebuild commands using
that directory; retain failed attempts and stop if the pilot forecast exceeds
600 inclusive CPU seconds. Run only one serial worker. The member relation and
enumerator use no historical input. Do not overwrite preserved receipts to run
a casual replay. The initial serialization failure is reproducible by using
attempt1's rebuild812.py with the otherwise byte-identical original sealed files.

The report is ordinary JSON plus a lossless line renderer, not a mathematical
proof certificate format. Z3/Python and the written induction remain trusted.
BULK_MANIFEST.json pins ignored witness data and runtime probe markers; all
bulk is regenerated deterministically by the above commands, except arbitrary
but valid Z3 witness choices may differ across Z3 versions. Counts, support and
report hashes do not depend on which satisfying Z3 witness is selected.
