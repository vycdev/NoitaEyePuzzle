#!/usr/bin/env python3
"""Authenticate the explicitly named historical definitions and public books."""
import hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parents[2];P=Path(__file__).resolve().parent
for q in json.loads((P/'PINS.json').read_text()):
 b=(R/q['path']).read_bytes()
 assert (len(b),hashlib.sha256(b).hexdigest())==(q['bytes'],q['sha256']),q['path']
seal=json.loads((R/'results/class_gated_dose_20261029/STUDY_SEAL.json').read_text())
books=[]
for q in seal['pins']:
 path=q['path']
 if '/generated/sources/' not in path and '/data/reference_texts/' not in path and '/data/raw/' not in path:continue
 local=R/path.removeprefix('/Users/vycdev/code/NoitaEyePuzzle-lane4/')
 b=local.read_bytes();assert (len(b),hashlib.sha256(b).hexdigest())==(q['bytes'],q['sha256']),str(local)
 books.append(str(local.relative_to(R)))
p=Path('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/class_gated_dose_20261029/generated/screen_packets.jsonl')
with p.open('rb') as f:
 h=hashlib.file_digest(f,'sha256').hexdigest()
assert p.stat().st_size==9162732 and h=='fcba66d35d963803d4031a27f23f2ba893507bc622a2482c0462ab71c6e0795e'
print(json.dumps({'definitions':len(json.loads((P/'PINS.json').read_text())),'unique_books':len(set(books)),'packet_bytes':p.stat().st_size,'packet_sha256':h,'status':'PASS'}))
