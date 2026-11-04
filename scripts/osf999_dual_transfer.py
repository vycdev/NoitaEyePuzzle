"""Reuse one fixed integer certificate proposal; verify it exactly on nulls.

This is proof verification for the SAME minimum-r law, not a new state map,
language score or threshold. No weights are tuned to any null packet.
"""
from osf999_common import *
from osf999_laws import successors
def plan():
 z=read(G/'outputs/eye_partition_proof_27.json');d=z['dual_certificate'];assert d
 write(R/'DUAL_TRANSFER_PLAN999.json',dict(weights=d['weights'],numerator=sum(d['weights']),proposal='One fixed integer weight vector from the completed frozen English Eye capacity proof; no optimization per null.',rule='Enumerate all feasible positive-weight predecessor subsets exactly. M is the maximum weight fitting an A-label successor bank. Since all83 predecessor labels partition into r banks, r*M >= total weight. Report ceil(total/M), an exact lower bound, not a minimum estimate.',alphabets=[27,30],packets='All16 fixed-seed certified Eye-parent nulls; no packet selection or retry. Existing primal partitions unchanged.',timing='Additional exact certificate-verification method declared after the parent proof and first matched-null CP outputs, before the full cohort is complete; same frozen statistic/model, no extra Eye decoder or state-map law application.',source_sha256=sha(ROOT/'scripts/osf999_dualcheck.cpp'),wrapper_sha256=sha(Path(__file__))))
def maximum(ct,A,weights):
 suc=successors(ct);bits=[]
 for s in suc:bits.extend([sum(1<<c for c in s if c<64),sum(1<<(c-64)for c in s if c>=64)])
 lib=C.CDLL(str(G/'dualcheck.dylib'));lib.dual999.argtypes=[C.c_void_p,C.c_void_p,C.c_int,C.c_void_p];data=(C.c_uint64*166)(*bits);ww=(C.c_int64*83)(*weights);st=(C.c_uint64*4)();assert lib.dual999(data,ww,A,st)==1;mask=int(st[2])|(int(st[3])<<64);members=[i for i in range(83)if(mask>>i)&1];union=set().union(*(suc[i]for i in members));assert len(union)<=A and sum(weights[i]for i in members)==st[1]
 return dict(maximum=int(st[1]),visits=int(st[0]),maximizer=members,successor_union=sorted(union))
def execute():
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/osf999_dualcheck.cpp'),'-o',str(G/'dualcheck.dylib')],check=True);f=read(R/'DUAL_TRANSFER_PLAN999.json');weights=f['weights'];tiny=[]
 for i in range(24):
  rng=random.Random(999082000+i);ct=[[rng.randrange(5)for _ in range(18)]];w=[rng.randrange(1,100)for _ in range(5)]+[0]*78;A=3;s=successors(ct);expected=max(sum(w[j]for j in range(5)if(mask>>j)&1)for mask in range(32)if len(set().union(*(s[j]for j in range(5)if(mask>>j)&1)))<=A);z=maximum(ct,A,w);assert z['maximum']==expected;tiny.append(dict(index=i,maximum=expected))
 fr=read(R/'FREE_R999.json');rows=[]
 for item in fr['eye_parent_nulls']:
  ct=read(ROOT/item['input_path'])['ciphertext']
  for A in[27,30]:
   z=maximum(ct,A,weights);bound=(sum(weights)+z['maximum']-1)//z['maximum'];old=item['free'][str(A)];assert bound<=old['upper_bound'];old['lower_bound']=max(old['lower_bound'],bound);old['minimum']=old['upper_bound']if old['lower_bound']==old['upper_bound']else None;old['label']='EXACT_MINIMUM'if old['minimum']is not None else'BOUNDED_MINIMUM';old['transferred_integer_certificate']=dict(z,numerator=sum(weights),lower_bound=bound,weights_sha256=digest(weights));rows.append(dict(index=item['index'],A=A,**old['transferred_integer_certificate']))
 fr['eye_strictly_below_every_null_certified']={str(A):fr['eye'][str(A)]['upper_bound']<min(z['free'][str(A)]['lower_bound']for z in fr['eye_parent_nulls'])for A in[27,30]};write(R/'FREE_R999.json',fr);write(R/'DUAL_TRANSFER999.json',dict(rows=rows,tiny_exhaustive=tiny,certificate=f,signals=fr['eye_strictly_below_every_null_certified'],no_null_weight_tuning=True,binary_sha256=sha(G/'dualcheck.dylib')));print(canon(dict(signals=fr['eye_strictly_below_every_null_certified'],bounds={str(A):[z['lower_bound']for z in rows if z['A']==A]for A in[27,30]})))
if __name__=='__main__':stage('stage1_dual_'+sys.argv[1],dict(plan=plan,run=execute)[sys.argv[1]])
