# Step797 exact reference regeneration

Read only the exact historical constructor/frame paths in794's INPUT_PINS
and788's named census/generated manifest. No packet, source, answer or Eye
file is needed. Keep historical bulk read-only. All new files below are
task-local; no new key, support, seed-state or ciphertext campaign is run.

The original START and CLOCK remain immutable. For computational replay copy
the committed797 code into a fresh results/k0_acceptance_reference_20261101_replay_X
directory and change only the launcher's task-directory string and common797's
START to the current UTC. Do not alter SPEC's model, finite domain, saved
input paths, order, arithmetic, controls or success rules. The observer pin
records the original independent implementation order; reuse is a replay,
not a new blind observer. The new namespace must have empty generated/.

Original execution commands, each collected before starting the next stage:

```sh
TASK797=results/k0_acceptance_reference_20261101
mkdir -p "$TASK797/generated/tmp" "$TASK797/generated/cache"
TMPDIR="$PWD/$TASK797/generated/tmp" clang++ -O2 -std=c++17 "$TASK797/launch797.cpp" -o "$TASK797/generated/launch797"
"$TASK797/generated/launch797" runtime 60 "$TASK797/runtime797.py"
"$TASK797/generated/launch797" controls 180 "$TASK797/controls797.py"
"$TASK797/generated/launch797" pilot 1800 "$TASK797/finite797.py" pilot
"$TASK797/generated/launch797" finite 1500 "$TASK797/finite797.py" full
"$TASK797/generated/launch797" inputs 600 "$TASK797/frames797.py"
"$TASK797/generated/launch797" native_pilot 1800 "$TASK797/native797.py" pilot
"$TASK797/generated/launch797" native_full 1800 "$TASK797/native797.py" full
"$TASK797/generated/launch797" validation 1800 "$TASK797/validate797.py"
```

The launcher uses absolute owner Python, unchanged754 bootstrap, -I -S -B,
first-statement markers/faulthandler and one-thread libraries. All temp/cache
paths are task-local after entry. Node uses --single-threaded --v8-pool-size=1
and inherited alarms are disabled. Launcher children have new owned groups;
only those handles/groups are signalled and collected. STARTUP_STALL means
under1 CPU second at90 wall seconds, with at most two collected relaunches.
The runtime stage proves direct collection and actual SIGTERM forwarding.

Controls seal before enumeration. Stop on a scientific mismatch, missing
on-time control or weak/slow pilot. Do not tune/enlarge the finite domain or
substitute a favorable native subset. The timing-only native pilot is fixed
indices0..7; all4096 or native NOT_MEASURED. Probabilities are exact p/2^768
plus certified directed intervals. The independent validator rebuilds all
tiny and saved-frame tables in empty storage, verifies native physical flow,
integer mantissa cap bounds, products, rendered numbers and every stratum.
No actual seeded feasibility, entropy or constructor-success claim follows.

The original two pre-row entry/join repairs are retained in REPAIRS.json and
their collected watcher receipts. They alter no model/input/scientific row.
The original strengthened mutant checks were resealed before the first pilot.

Delivery-only commands (do not run report/ledger on a computational replay):

```sh
"$TASK797/generated/launch797" report 120 "$TASK797/deliver797.py" report
"$TASK797/generated/launch797" ledger 120 "$TASK797/deliver797.py" ledger
"$TASK797/generated/launch797" map 120 "$TASK797/deliver797.py" map
"$TASK797/generated/launch797" map_tests 120 "$TASK797/deliver797.py" tests
"$TASK797/generated/launch797" close 120 "$TASK797/deliver797.py" close
git -c pack.threads=1 -c index.threads=1 -c maintenance.auto=false -c gc.auto=0 add notes/K0_ACCEPTANCE_REFERENCE_20261101.md notes/IDEAS.md notes/pending README.md data/research-map.json research-map.html results/k0_acceptance_reference_20261101
"$TASK797/generated/launch797" budget 120 "$TASK797/deliver797.py" budget
git -c pack.threads=1 -c index.threads=1 -c maintenance.auto=false -c gc.auto=0 commit -m 'Prove and validate exact iid eight-swap acceptance reference'
git -c pack.threads=1 -c index.threads=1 -c maintenance.auto=false -c gc.auto=0 push origin main
```

If another lane advances main, use the same per-command options with
git pull --rebase, preserve both scientific notes and all historical control
qualifications, rebuild map/tests and staged budget after any ledger edits,
then push again. Never modify AGENTS or historical scientific receipts.
GENERATED_MANIFEST.json hashes full ignored scientific/validation bulk;
mutable logs, heartbeat files and tmp/cache are excluded.
