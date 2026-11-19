# READERSOFF716 reproduction

Use macOS arm64, Python 3.12, NumPy 2.5.4 and python-sat 1.9.dev17 with CaDiCaL 3.0.0. Keep OpenBLAS and OpenMP at one thread. The drivers start at most two workers and use the awake clock, a 4 GiB per-child watchdog and a 6 GiB launch disk floor.

Retain `generated/ro1475/` as ignored bulk in a separate reproduction clone. Restore the four scoring tables and the two native programs from their verified pins. The binary build receipts identify the sources and compiler commands. The 1470 archives are the exact paths in its input, refuter and output seals. The 1466 replay uses the published en0 packet, root and lean output from lane 2. The 1469 opened samples use the four packet and evaluator paths from lane 1 in read-only mode.

Initialize a new local clock before a repeat and retain the published receipts separately. Run the two opened drivers in this order from a clean task output directory.

```sh
export PATH="/Users/vycdev/eyeloop/venv/bin:$PATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B scripts/ro1475_opened.py correctness
python -B scripts/ro1475_opened.py opened
```

Fresh-stage commands are `python -B scripts/ro1475_panel.py freeze`, then `generate`, `solve` and `grade`. The freeze searches a freshly fetched origin tree for candidate source identities and aliases. The source receipt gives the catalogue, archive, edition and body hashes and exact fetch URLs. The Finnish works came from the National Library of Finland's Classics Library via Kielipankki, with VRT source distributed under CC BY 4.0. To run discovery again, download both `nlfcl-fi-vrt.zip` and its `.md5` file from the public archive directory into `generated/ro1475/sources/`. The source code checks the checksum and reconstructs each chosen work from the surface-token column. [Public archive and attribution](https://www.kielipankki.fi/download/nlfcl/fi/vrt/) For exact regeneration of this panel, restore those edition bytes and the released seeds and use the published protocol with a new local clock. Publish the protocol before generation, the input seal before search, and the output and decision seals together before grading. Search is awake-time limited. A repeat can preserve the packet and vary the endpoint reached before the cap.

The local reports point to the solver snapshots, certificate witnesses, layout scans and logged child records. The bulk manifest gives their hashes and sizes. The passage bytes and keys of future fresh tests stay outside Git.
