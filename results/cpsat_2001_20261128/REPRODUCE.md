# Reproduce step 2001

The inputs are synthetic Separator16 practice decks. The development panel is the original four-deck replication cohort from step 1966. The fifth deck is step 1993's fixed-size English comparison. The intake checks the tracked archive pins, reads the synthetic evaluator copies from this clone or lane 1, and writes its own copies. The step [1966](../joinlow_1966_20261128/REPRODUCE.md) and [1993](../widesep_1993_20261128/REPRODUCE.md) procedures document regeneration of those archive inputs. No archived reader is called by the step 2001 runner.

Use the recorded OR-Tools build and platform in START.json. Run from the repository root on a separate experimental copy with a fresh awake-clock receipt. The original receipts belong to the original clock.

```sh
out=results/cpsat_2001_20261128
python=$HOME/eyeloop/venv/bin/python
mkdir -p "$out/generated/oracle"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
export PYTHONDONTWRITEBYTECODE=1
clang -O2 -Wall -Wextra -Werror scripts/cp2001_limit.c -o "$out/generated/cp2001_limit"
"$python" -B scripts/cp2001_data.py "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
"$out/generated/cp2001_limit" 5368709120 360 "$python" -B scripts/cp2001_oracle.py toys "$out/TOYS.json" 200300
for tag in fresh-EN1 fresh-EN2 fresh-FI1 fresh-FI2 1993-EN1-m16; do
  "$out/generated/cp2001_limit" 5368709120 120 "$python" -B scripts/cp2001_oracle.py practice "$out/generated/oracle/$tag.json" "$tag"
done
"$python" -B scripts/cp2001_run.py freeze
# Commit and push the freeze before the pilot.
"$python" -B scripts/cp2001_run.py run
```

The runner reuses finished case receipts after an interruption. Each packet, solver log, launcher log and recovered key is pinned in its case receipt. A key file is written after physical replay of all nine messages and before answer scoring. The worker is given the packet and a local output directory. The evaluator reads synthetic answers after sealing the panel dispositions and output hashes.

## Symmetry and replay classes

Let `Q[p]` be the reset glyph, `R[a]` the reader at letter `a` and `M[d]` the space move's source for destination `d` after advance. For any offset `s` the translated key has `Q′[p] = Q[p+s]`, `R′[a] = R[a]-s`, and `M′[d] = M[d+s]-s`, all modulo the deck size. Read and update commute with this change of coordinates and support size is preserved. Choosing `s = R[space]` picks exactly one rotation. The regular one-cycle advance is written as `+1` by numbering sites in its cyclic order. Starting from the space reader fixes the origin even when the original coordinate labels or the representation of advance are unknown.

Every ordinary letter has the same update law. Any permutation of ordinary names, applied to the readers and the decoded text together, preserves the ciphertext. The equality-pattern packet gives each seen name its token at first occurrence, leaving only absent names permutable. Giving these remaining names to their reader sites in ascending order picks exactly one naming for each rotation-normalized key. The no-symmetry audit removes the zero-space and absent-site inequalities while keeping the observed equality tokens of the packet.

Two different mechanisms can still read the same text after a shared renaming of absent names. The exhaustive class collector identifies those keys by canonical first use of absent names in the complete messages, keeping all observed tokens and space fixed. For the class blocker, equality to a class requires each anchored token to match, each repeated absent token to match its first occurrence and the distinct absent tokens to map to distinct absent names. The conjunction is necessary and sufficient because the resulting partial injection extends to a bijection of all absent names. The independent oracle enumerates all legal mechanical keys by move, sites and reset completions. It compares key sets and replay classes with both constraint settings. This is the plaintext-equivalence distinction used by steps 1878 and 1966.
