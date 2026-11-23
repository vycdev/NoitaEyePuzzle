# Reproduction

Use the repository's Apple Silicon macOS environment and `~/eyeloop/venv/bin/python`. The freeze pins the predecessor scripts, model assets, program files, and the shared source-reservation receipts. The archived regression reads the named 1685 packet, crop-key, stock-pool, and answer files, and the named 1688 pool receipts. The two previously overflowing repairs start from the same archived stock pools.

The run-local native libraries were built with these commands after creating `generated/poolstream660_1690/tmp/reference/` and recording the start clock.

```sh
~/eyeloop/venv/bin/python -B scripts/ps1690_native.py
clang++ -O3 -std=c++17 -dynamiclib -Iscripts generated/poolstream660_1690/tmp/ps1690_stock.cpp -o generated/poolstream660_1690/tmp/stock.dylib
clang++ -O3 -std=c++17 -dynamiclib -Iscripts generated/poolstream660_1690/tmp/ps1690_trace.cpp -o generated/poolstream660_1690/tmp/trace.dylib
for library in deadline diagnosis reopen; do
  cp "generated/poolrepair660_1688/tmp/$library.dylib" "generated/poolstream660_1690/tmp/$library.dylib"
done
cp generated/poolrepair660_1688/tmp/trace.dylib generated/poolstream660_1690/tmp/reference/trace.dylib
cp generated/poolrepair660_1688/tmp/deadline.dylib generated/poolstream660_1690/tmp/reference/deadline.dylib
```

Run `~/eyeloop/venv/bin/python -B scripts/ps1690_run.py verify` and commit the freeze. Run the same entry point with `regression` next. When the regression passes, commit its receipt and run `opened`. When the opened gate passes, commit its receipt and run `draw`. Commit the generated panel's public commitments before `solve`. Commit the blind decision receipts before `grade`. The opened plant and control seeds are in the freeze. Any sealed plant seeds are stored with the generated evaluator answers.
