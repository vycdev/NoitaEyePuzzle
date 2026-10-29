"""Rebuild descriptive aggregates from sealed rows/tests into a new owned directory."""
import sys,json
sys.dont_write_bytecode=True
from pathlib import Path
from inputs267 import ROOT,load,jl,pin,dump
from audit267 import tables
if __name__=='__main__':
 dest=ROOT/'generated/replay_summary'
 assert not dest.exists(),'preserve existing replay attempt'
 for p in load(ROOT/'OUTPUT_SEAL.json')['files']:assert pin(p['path'])==p
 rows=list(jl(ROOT/'generated/main/rows.jsonl'));tests=load(ROOT/'ALL_TESTS.json');out=tables(rows,tests);dest.mkdir()
 receipts=[]
 for name,data in zip(('BOOK_TABLE.json','COHORT_TABLE.json','LANGUAGE_RATES.json'),out):
  dump(dest/name,data);assert (dest/name).read_bytes()==(ROOT/name).read_bytes();receipts.append(pin(dest/name))
 dump(dest/'REPLAY_RECEIPT.json',dict(status='PASS',files=receipts,new_data=False,new_inference=False))
 print(json.dumps(dict(status='PASS',rows=len(rows),tests=len(tests),book_cells=len(out[0]),destination=str(dest))))
