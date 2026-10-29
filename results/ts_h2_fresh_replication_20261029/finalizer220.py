"""Reconstruct decisions from sealed rows and independently verify packet bindings."""
import json,sys,hashlib
from pathlib import Path
from inference220 import outcome
from validation220 import subset_tail
P=Path(__file__).resolve().parent;G=P/'generated'
from study220 import check,score,records,digest

def final(rows,packets,trials):
 assert len(rows)==len(packets)==128
 idx={}
 for row,q in zip(rows,packets):
  check(q); assert score(q)==row
  key=(row['trial'],row['h'],row['control']);assert key not in idx;idx[key]=row
 assert set(idx)=={(t,h,c) for t in trials for h in (2,4) for c in (False,True)}
 d=[idx[t,2,False]['S2']-idx[t,4,False]['S2'] for t in trials];num,den=subset_tail(d)
 hits={k:sum(idx[t,2,False]['hits'][k] is True for t in trials) for k in idx[trials[0],2,False]['hits']}
 zero=all(x['doubles']==0 for x in rows)
 return {'pass':sum(d)/32>=3 and num/den<.01 and min(hits.values())>=4 and zero,'numerator':num,'denominator':den,'hits':hits,'mean':sum(d)/32}
if __name__=='__main__':
 seal=json.loads((P/'CIPHERTEXT_SEAL.json').read_text());assert digest(G/'sealed_ciphertexts.jsonl')==seal['sha256']
 rows=json.loads((G/'rows.json').read_text()); packets=list(records(G/'detected.jsonl'));trials=json.loads((P/'PROTOCOL.json').read_text())['trials'];r=final(rows,packets,trials)
 import copy
 bad=copy.deepcopy(rows);bad[0]['S2']+=1
 try:final(bad,packets,trials)
 except (AssertionError,ValueError):pass
 else:raise AssertionError('corrupted row accepted')
 saved=json.loads((P/'RESULT.json').read_text());assert r['pass']==(saved['status']=='PASS') and r['numerator']==saved['test']['numerator'] and r['hits']==saved['structure_hits']
 (P/'FINALIZER.json').write_text(json.dumps(dict(r,corrupt_row_rejected=True),indent=2)+'\n')
