# Reproduce step 1392 Stage 0

Run on the Mac with the pinned 1386 binary, step 1389 en1 packet and revealed key, and the step 1378 dev en0 packet and round-trip witness. S and 4-gram tables remain pinned. The code applies the same single-thread environment and the native executable sets background priority. Allow only these two solver children. Use a new replay directory.

```sh
replay_dir="$PWD/generated/nc1392/replays/replay1"
runner="scripts/nc1392_run.py"
py="/Users/vycdev/eyeloop/venv/bin/python"
"$py" -B "$runner" init "$replay_dir"
"$py" -B "$runner" reference "$replay_dir" &
reference_pid=$!
"$py" -B "$runner" roundtrip "$replay_dir"
wait "$reference_pid"
"$py" -B "$runner" audit "$replay_dir"
```

The replay process returns a nonzero status if it lacks the exact full expansion count, order digest, or first certificate at the shared 1,200-second Stage 0 deadline. The subsequent audit checks whatever complete prefix and retained first witness the process wrote. The original run used the archived reference packet byte-for-byte, and ended before the full hash could be checked. Setup and machine load can change how many nodes fit under the cap. The logging prototype in ignored preparation storage was only tested on a one-node known-key control.
