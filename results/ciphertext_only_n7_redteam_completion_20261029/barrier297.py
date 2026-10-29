"""Additional pre-freeze adversarial checks on the production paths."""
import copy,json,sys
from fractions import Fraction as Q
from pipeline290 import *
from check290 import controls
clock('barrier_before')
history()
from prefix import coefficient as pinned
states=[100*k+10*nf+ng for k in range(4) for nf in range(k+1) for ng in range(k-nf+1)]
assert len(states)==20
for state in states: assert coefficient(state)==pinned(7,state)*Q(54,35)

def rejects(fn):
 try: fn()
 except (AssertionError,ValueError,KeyError,IndexError,TypeError): return
 raise AssertionError('mutation survived')
a=align([[0,0]],[[1,1]],3); x=canonical_alignment(a,3,[2]);assert x['permutation_guess_to_truth']==[1,0,2]
assert canonical_alignment(json.loads(json.dumps(a)),3,[2])==x
for perm in ([0,0,2],[0,1,3],[False,1,2]):
 y=copy.deepcopy(x);y['permutation_guess_to_truth']=perm;rejects(lambda:canonical_alignment(y,3,[2]))
assert align([[0,1,2],[0,1,2]],[[1,2,0],[2,0,1]],3)['distance']==3
plants=list(range(290090000,290090004));nulls=list(range(290091000,290091004))
rows=read('generated/REHEARSE_ROWS.json')['rows']; assert clean_finalize('REHEARSE',plants,nulls)['plants_success']==4
for mutate in ('residual','permutation','boolean','key','ciphertext'):
 y=copy.deepcopy(rows);cert=y[0]['certificate']
 if mutate=='residual': cert['alignment']['residual_coordinates']=[[0,0]];cert['alignment']['distance']=1
 if mutate=='permutation': cert['alignment']['permutation_guess_to_truth']=[0,0,2]
 if mutate=='boolean': cert['alignment']['permutation_guess_to_truth'][0]=False
 if mutate=='key': cert['returned_key']['actions'][0][0]=99
 if mutate=='ciphertext': cert['ciphertext_sha256']='0'*64
 rejects(lambda:verify_rows(y,plants,nulls))
for y in (rows[:-1],rows+[rows[0]], [rows[0]]*8): rejects(lambda:verify_rows(y,plants,nulls))
# Claims and hashes are checked against the original witness streams, not trusted.
y=copy.deepcopy(rows);y[1]['no_key']=True;y[1]['census']['complete_keys']=1;rejects(lambda:verify_rows(y,plants,nulls))
y=copy.deepcopy(rows);y[1]['census']['complete_keys']=1;y[1]['no_key']=False;rejects(lambda:replay_science(y,plants,nulls))
# False zero-key claim against a nonempty, hash-valid exhaustive stream.
y=copy.deepcopy(rows[0]); y['no_key']=True; y['aggregation_empty']=True; y['census']={'complete_keys':0}
rejects(lambda:replay_science([y],[],[plants[0]]))
# A real child that writes a partial selection before timing out must be overwritten.
name='late297'; path=ROOT/f'generated/solver/{name}.output.json'
if path.exists(): path.unlink()
cmd=[sys.executable,'-c',"from pathlib import Path; import time; Path(%r).write_text('{\\\"accepted\\\":true}'); time.sleep(5)" % str(path)]
assert execute('unused',name,0,whole=.2,command=cmd)=='timeout'
assert read(f'generated/solver/{name}.output.json')['accepted'] is False
rejects(lambda:execute('unused',name,0,whole=.2,command=cmd))
save('BARRIER297.json',{'status':'PASS','coefficient_states':len(states),'unused_label_bijection':True,'tuple_list_roundtrip':True,'malformed_permutation_and_boolean_rejected':True,'global_alignment':True,'semantic_mutations_rejected':True,'own_child_late_selection_rejected':True,'checkpoint':clock('barrier_after')})
