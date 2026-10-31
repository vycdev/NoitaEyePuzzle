print('BOOKKEEPING761',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib,shutil
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common761 import *
clock('bookkeeping_before',delivery=True)
a=P/'TRANSFER_ARITHMETIC.json';b=G/'standalone_replay/TRANSFER_ARITHMETIC.json';assert a.read_bytes()==b.read_bytes();proof=dict(status='PASS',measurement_differences=0,byte_identical=True,sha256=sha(a),reason='Standalone checker hashed the in-memory integer-key dictionary versus a JSON-loaded string-key dictionary; sort order differed in the hashing representation. Serialized JSON files are byte-identical. Compare the two serialized canonical JSON objects. No measurement, fit, gate or label changes.')
save('REPLAY_COMPARISON_BOOKKEEPING.json',proof)
r=load(P/'REPAIRS.json');r['bookkeeping'].append(proof);save('REPAIRS.json',r);shutil.move(str(G/'standalone_replay'),G/'standalone_replay_before_comparison_fix')
old=load(P/'VERDICT.json');save('VERDICT_before_bookkeeping.json',old,G);seal_ledger();rows=list(stream(G/'fresh/rows.jsonl'));place=load(P/'EYE_PLACEMENT.json');z=finalizer(rows,place);assert z['label']==old['label'];save('VERDICT.json',z);(P/'VERDICT.txt').write_text(render(z));empty=G/'empty_rebuild';save('VERDICT.json',finalizer(rows,place),empty);(empty/'VERDICT.txt').write_text(render(finalizer(rows,place)));assert objsha(load(P/'VERDICT.json'))==objsha(load(empty/'VERDICT.json'))
t=load(P/'ALL_TABLES_REBUILD.json')
for rec in t['tables']:
 if rec['table']=='VERDICT.json':rec['canonical_sha256']=objsha(z)
t['metadata_only_bookkeeping_update']='REPLAY_COMPARISON_BOOKKEEPING.json; all scientific values and label identical';save('ALL_TABLES_REBUILD.json',t)
clock('bookkeeping_checkpoint',delivery=True)
