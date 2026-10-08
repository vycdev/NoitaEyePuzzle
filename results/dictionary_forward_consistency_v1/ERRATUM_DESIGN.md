# Erratum: canonical greedy consistency

The result in `RESULT_v2.json` tested decoder acceptance under a free label→index map. That is weaker than the requested greedy encoder model. A decoder can expand a legal index stream into text even when the same text would cause a greedy LZW encoder to choose a different stream, because a proposed extension phrase may already exist. The earlier conclusion that no phrase-based rejection beyond availability follows was too broad; retain it only as a statement about decoding alone.

## Finite synthetic question
For seed dictionary `{0:'0',1:'1'}`, and each available integer index sequence of length at most 6, compare:
1. exact standard LZW decode, including `code == nextIndex` KwKwK; and
2. greedy re-encode of the decoded text under the same seed dictionary.

The sequence is canonically valid iff re-encoding reproduces it exactly. Separately verify the equivalent transition rule: at every decoder transition, `prevPhrase + first(currentPhrase)` must not already be in the dictionary before it is appended. This tests phrase novelty, which is missing from pure availability and repeated-pair tests.

Specific witness: indices `[0,1,0,3]` decode to `01010`. The transitions add `01` at index 2 and `10` at index 3, then transition `0→3` proposes `01` again. Decoder-only accepts; canonical greedy re-encoding emits a different sequence. Its adjacent code pairs are all distinct and all indices are available.

## Scope and limitation
Generated finite controls only; no archived message inputs. This demonstrates a stronger necessary condition for a fixed code-index mapping, not a new actual-data result. A useful code-independent screen would still need to handle unknown injective label→index assignments and reset boundaries. Within one reset segment, if the same predecessor code `a` is followed by distinct successors `b,c`, canonical novelty implies `first(D[b]) != first(D[c])`: equal first characters would recreate the same extension phrase `D[a]+x`. This is a necessary coloring condition on outgoing successors using the `m` initial alphabet symbols; it may be weaker than existing index-inventory bounds, so do not claim an Eye exclusion or novelty result without testing under a separately frozen mapping menu.
