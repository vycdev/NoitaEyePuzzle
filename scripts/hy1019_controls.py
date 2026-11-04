import sys;sys.dont_write_bytecode=True
from hy1019_batch import *
def cached(batch,name,p,arm):
 op=G/f'outputs/{name}.jsonl'
 if not op.exists():return batch.solve(name,p,arm)
 rows=[json.loads(z)for z in op.read_text().splitlines()];s=next(json.loads(z)for z in(G/'CALLS1019.jsonl').read_text().splitlines()if json.loads(z)['name']==name);assert sha(op)==s['output_sha256'];return rows[:-1],s
def main():
 clock('stage1_controls_begin');sums=[];sets=[];faults={}
 with Batch(2,7)as b:
  for i in range(12):
   p=packet995(PG/f'inputs/control_lds_tiny{i}.in');rng=random.Random(1019011000+i);q=list(range(7));rng.shuffle(q);p['seed_names']=[dict(keyword=[x,k,0,0],q=q)for x,k in itertools.product(range(2),repeat=2)]
   out,s=cached(b,f'control_seed_tiny{i}',p,5);sums.append(s);old=[json.loads(z)for z in(PG/f'outputs/control_base_tiny{i}.jsonl').read_text().splitlines()]
   signature=lambda rr:{(tuple(h['keyword']),tuple(h['q']))for h in rr if h['type']=='witness'}
   assert signature(out)==signature(old)and s['status']in['EMPTY','EXHAUSTIVE'];sets.append(dict(case=i,keys=s['keys'],same_complete_set=True))
   if i==0:
    truth=next(h for h in old if h['type']=='witness');p['domains'][0]=[1-truth['keyword'][0]];out2,ss=cached(b,'control_dropped_keyword',p,5);sums.append(ss);faults['dropped_keyword']=signature(out2)=={h for h in signature(old)if h[0][0]in p['domains'][0]}and signature(out2)!=signature(old)
 whole=[]
 for A,i in [(27,0),(30,1)]:
  with Batch(A)as b:
   for arm in [1,2,5]:
    p=packet995(PG/f'inputs/control_whole_a1_p{i}.in');p.update(limit=1,cap=10,seed_names=[]);out,s=cached(b,f'control_whole_A{A}_a{arm}',p,arm);sums.append(s);hs=[h for h in out if h['type']=='witness'];assert len(hs)==1
    whole.append(dict(A=A,arm=arm,name=s['name']))
 seal('CONTROL_OUTPUT_SEAL1019.json',sums)
 for row in whole:
  p=packet995(G/f'inputs/{row["name"]}.in');out=[json.loads(z)for z in(G/f'outputs/{row["name"]}.jsonl').read_text().splitlines()];h=next(h for h in out if h['type']=='witness');ans=read(PG/f'answers/control{0 if row["A"]==27 else 1}.json');assert verify(h,p)==ans['text'];row['exact_physical']=True
 ans=read(PG/'answers/control0.json');q=ans['q'][:];q[0]=q[1]
 try:PHYSICAL.encrypt('M61_A4',ans['keyword'],q,ans['text'],27)
 except AssertionError:faults['nonbijective_naming']=True
 faults['missing_reset']=PHYSICAL.encrypt('M61_A4',ans['keyword'],ans['q'],[flatten(ans['text'])],27)[0]!=flatten(PHYSICAL.encrypt('M61_A4',ans['keyword'],ans['q'],ans['text'],27))
 assert len(faults)==3 and all(faults.values());write(R/'CONTROLS1019.json',dict(status='PASS',reduced=sets,whole=whole,faults=faults,completeness='Arm5 changes order only; all original states retained in increasing exact discrepancy bands.'))
 clock('stage1_controls_complete')
if __name__=='__main__':main()
