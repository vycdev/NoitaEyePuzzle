# CLI audit revision v2 (synthetic only)

This is a separate revision; files in the parent folder preserve the initial
run's tables and pin record. The initial C++ source byte stream is unavailable
for exact restoration after a summary-column edit. Its recorded SHA-256 remains
in the parent `RUN_SUMMARY.json`; do not treat the reconstructed parent source
as that pinned byte stream.

## Frozen model and menus

Model is the fixed ordered eight-body global-coordinate fractionation model
specified in the parent `STARTED.md`: one of six base-5 digit-slot
permutations per body, concatenate transformed digits, output full triples
from each complete global `3B`-digit block, ignore the trailing incomplete
global block only. Do not restart/truncate at body boundaries.

Before executing controls, freeze the C++ checker and Python driver by the
hashes below. Small controls: two- and three-body bodies already named in the
driver, widths `2,3,4`, cap `125`; independently brute-force all `6^b` global
axis assignments. Positive checks: saved deterministic synthetic fixtures
`B=17,m=20`, `101,26`, `200,30`, `457,30`, `914,30`; check each fixture at
its planted width and cap, as well as exact vector round-trip. Also repeat the
fixed-formula synthetic full-size sweep on every integer `B=1..914`, cap 30.
The sweep input is a separate deterministic synthetic stream and is not used
as a planted positive.

No actual, corpus, scratch, private, or ninth input; no GUI or installation.

## Source freeze

C++ source SHA-256: `d99205664811b47c49fdf3de4f15bb0172c50a395613b68b854437427a21b5d9`.
Frozen driver SHA-256: `5dae11d3c50ac82271d74236103bd927bf725ea1c2c100bdc95b11be48056369`.
Frozen planted positive input pins (CSV body streams):

| B | m | SHA-256 |
|---:|---:|---|
| 17 | 20 | `e2e6a18bde067f74499c0a26024595dc4c4682016b25b17e788896c59f000b01` |
| 101 | 26 | `14e613786ac26791b3886a6b312d9d6f115a7485aa02721df5f43228791fdcdb` |
| 200 | 30 | `7938c5d33a81fb43919ec6e7455bff8613d80fac27764f9e94241a07aa47ac90` |
| 457 | 30 | `b2d2228b88cd05164e7ee34842e72a42a94b7422f524485e0f238c4c5b07f1fa` |
| 914 | 30 | `461b8a36a9e623d3e5081e77e8ca03b2a8bee683c5249413a6c1154e376cb011` |

The five JSON fixture pins are separately recorded in the runner's summary.
All fixture files were generated before this freeze from the pinned driver;
the authoritative control run begins after this record.
