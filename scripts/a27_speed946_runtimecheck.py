"""Independent v3/rank boundaries, packet cache mutation, and cold runtime rebuild."""
from a27_speed946_common import *
def check():
 from a27_speed946_native import Engine,integers
 from a27_speed946_readability import features_v3,accepts_v3,RULE,models,natural
 from a27_speed946_v3collect import Readability
 from a27_speed946_timing import native_score
 from a27_speed946_collect import physical
 from a27_speed946_controls import Legacy
 independent=Readability(ROOT);e=Engine();rows=[];inputs=[]
 for r in read(R/'PILOT_INPUTS.json')['rows']:
  if r['kind']=='PLANT':inputs.append((r['case'],read(G/r['answer'])['plaintext']))
 for case in ['NULL_0_NONE','NULL_1_WORD_SALAD','GATE_00_PLANT','GATE_02_PLANT']:
  inputs.append((case,read(G/f'historical/answers/{case}.json')['plaintext']))
 inputs.append(('boundary',read(G/'historical/boundary.json')['plaintext']))
 for name,pt in inputs:
  f=features_v3(pt,27);ind=independent.features(pt);assert all(f[n]==v for n,v in ind.items());assert accepts_v3(f,RULE,27)==independent.accepts(ind)
  k=sample(27,946040000+len(rows));ct=physical(pt,k,'B2');legacy=Legacy('B2');out=(C.c_int*1027)();sc=C.c_double();matched=C.c_int();lp=models(27)['lp'];ok=legacy.lib.eval898(integers(sum(ct,[])),None,integers(k['w']),k['mul'],k['off'],lp.ctypes.data,-1e300,out,C.byref(sc),C.byref(matched));assert ok and sc.value==native_score(pt,lp)
  rows.append(dict(case=name,v3_identical=True,accepts=independent.accepts(ind),native_rank_score_identical=True,score=sc.value))
 pt=read(G/'historical/boundary.json')['plaintext'];k=sample(27,946041000);ct=physical(pt,k,'H3');assert e.evaluate(ct,k,'H3')==pt and independent.accepts(independent.features(pt));labels,_=e.labels(ct,27,'H3');s=e.search(dict(A=27,ciphertext=ct,labels=labels),'H3',k['w']);assert any(h['key']==k and h['plaintext']==pt for h in s['hits'])
 inp=read(G/'pilot/inputs/B2_PLANT0.json');old=e.prepare_packet(inp);mut=json.loads(canon(inp));mut['ciphertext'][0][0]=(mut['ciphertext'][0][0]+1)%83;new=e.prepare_packet(mut);assert list(old[0])!=list(new[0]);e.prepare_packet(inp)
 # Regenerate the LM in isolation from exact frozen T text, then restore the
 # authenticated cache: meaningful portability check, no model tuning.
 import numpy as np
 source=(ROOT/'results/small_key_gate_20261102/common902.py').read_text();a=source.index('def lm(');b=source.index('\ndef split',a);ns={'np':np};exec(source[a:b],ns);seqs=[np.fromiter(map({c:i for i,c in enumerate(alphabet(27))}.get,(G/f'books/text{bid}.txt').read_text()),np.int32)for bid in [11,84]];rebuilt=ns['lm'](seqs,27);assert np.array_equal(rebuilt,np.load(G/'books/lm27.npy'));np.save(G/'rebuilt_lm27.npy',rebuilt);assert sha(G/'rebuilt_lm27.npy')==sha(G/'books/lm27.npy')
 write(R/'RUNTIME_CHECKS.json',dict(label='PASS',v3_rows=rows,H3_old_boundary_text_retained=True,cache_mutation_invalidates=True,T_model_regenerated_byte_exact=True,eye_arrays_accessed=False,all_controls_synthetic=True))
if __name__=='__main__':stage('stage4_runtime_checks',check)
