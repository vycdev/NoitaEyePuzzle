"""Recheck frozen scientific bulk hashes after every solver child has exited."""
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common880 import *
m=read(D/'MANIFEST.json');pins=m['files']+m['source_pins']+[m['public_corpus']]
for p in pins:assert filepin(p['path'])==p,('bulk pin mismatch',p['path'])
write(D/'BULK_INTEGRITY.json',dict(passed=True,checked_files=len(pins),scientific_files=len(m['files']),excluded='operational stdout logs, caches and temporary files'))
checkpoint('bulk_integrity_complete',passed=True,checked_files=len(pins))
