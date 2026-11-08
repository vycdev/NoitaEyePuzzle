"""Compact commitments to own ignored artifacts; no external input traversal."""
from bp1206_common import *
rows=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()and not p.name.endswith('.tmp')]
dump('GENERATED_MANIFEST1206',dict(utc=utc(),files=len(rows),bytes=sum(p['bytes']for p in rows),rows=rows,scope='Own generated/bp1206 only. Historical runtime and native return bytes preserved, not regenerated as fresh tests.',regenerate='Public assets: python -B scripts/bp1206_prepare.py. Synthetic packet/return verification: python -B scripts/bp1206_replay.py within a newly authorized task clock. Exact quotient and reduced cases: compile the pinned C++ sources with clang++ -O3 -std=c++17 and use commands in CHILDREN1206.jsonl; scientific deterministic fields/class tables reproduce, runtime/resource bytes do not.',dependencies='Python3.12,numpy,Appleclang++,macOSlibproc; no new package installed'))
print('MANIFEST',len(rows),sum(p['bytes']for p in rows),flush=True)
