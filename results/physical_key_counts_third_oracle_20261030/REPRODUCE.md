# Reproduction

Run from the repository root on macOS with Python 3 and clang++; all scripts use the standard library. No network, Eye data or external source files are needed. The sealed historical recipe came from `results/isomorph_bit_budget_20261030/count.cpp` after the independent seal; the fixture-only adapter is included here. `generated/` is ignored bulk storage, including synthetic keys and plaintexts. Use a fresh checkout or remove only this task's generated directory before reproduction.

```sh
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p results/physical_key_counts_third_oracle_20261030/generated/tmp
export TMPDIR="$PWD/results/physical_key_counts_third_oracle_20261030/generated/tmp"
cd results/physical_key_counts_third_oracle_20261030
clang++ -O3 -std=c++17 counter.cpp -o generated/counter
clang++ -O3 -std=c++17 historical_fixture.cpp -o generated/historical_fixture
clang++ -O3 -std=c++17 same_text.cpp -o generated/same_text
python3 check.py > generated/check.json
python3 controls.py > generated/controls.json
python3 mechanics_tests.py > generated/mechanics_tests.json
python3 route_tests.py > generated/route_tests.txt
python3 envelope_test.py > generated/envelope_test.txt
python3 historical_count.py > generated/historical_counts.json
printf '[[6,3,1,372010001]]\n' > generated/pilot_spec.json
python3 route.py create generated/pilot_spec.json generated/pilot_route
python3 route.py rebuild generated/pilot_route/table.json generated/pilot_rebuilt
python3 route.py create CENSUS_SPEC.json generated/census
python3 report.py generated/census/table.json generated/historical_counts.json > generated/sealed_CENSUS_REPORT.md
perl -0777 -pe 's/\n+\z/\n/' generated/sealed_CENSUS_REPORT.md > generated/census_report.md
cmp CENSUS_REPORT.md generated/census_report.md
cmp COUNTS.txt generated/census/report.txt
python3 route.py rebuild generated/census/table.json generated/reconstruction
python3 report.py generated/reconstruction/table.json generated/historical_counts.json > generated/reconstruction/sealed_CENSUS_REPORT.md
cmp generated/sealed_CENSUS_REPORT.md generated/reconstruction/sealed_CENSUS_REPORT.md
perl -0777 -pe 's/\n+\z/\n/' generated/reconstruction/sealed_CENSUS_REPORT.md > generated/reconstruction/CENSUS_REPORT.md
cmp CENSUS_REPORT.md generated/reconstruction/CENSUS_REPORT.md
python3 factor_audit.py > generated/factor_audit.json
cmp FACTORS.json generated/factor_audit.json
python3 diagnostic_verify.py > generated/diagnostic_verify.json
python3 same_text.py > generated/same_text.json
cmp SAME_TEXT.json generated/same_text.json
python3 final_report.py generated/same_text.json > generated/reconstruction/FINAL_REPORT.md
cmp ../../notes/PHYSICAL_KEY_COUNTS_THIRD_ORACLE_20261030.md generated/reconstruction/FINAL_REPORT.md
```

`route.py rebuild` verifies the input table by independently recounting it, then regenerates every fixture and recounts again in a previously absent destination. `route_tests.py` removes and recreates only its owned rehearsal directories. The census protocol and seed mapping are frozen in `CENSUS_FREEZE.json`; executable and source hashes for the original run are in the generated manifest. Timing and binaries need not reproduce byte-for-byte across machines. `same_text.cpp` is a post-seal diagnostic derived from the new counter and is not an additional independent oracle. No old result tables are consulted for fresh counts.
