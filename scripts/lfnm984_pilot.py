from lfnm984_common import *
from lfnm984_search import call
from lfnm984_source import packet
from lfnm984_nulls import null904
SHAPES={'SHAPE981':[36,36,36,7,13,7,30,30,30],'SE':[48,48,48,5,9,5,20,20,20],'SW':[24,24,24,5,9,5,40,40,40]}
def main():
 clock('stage1_before');start=used()
 write(R/'PILOT_FREEZE984.json',dict(shapes=SHAPES,plants='981 ladder1_0..3, read only; development only',cap=60,choice='fewest required letters with >=3/4 exact exhaustive recoveries and all wrong/null exhaustive zero; ties SHAPE981',wrong='one fresh natural 981 pilot-book packet per plant; seed984001000+i',null='981 kernel seed984002000+i; protect18 planted pairs',time_budget=1800,grid=36,nominal_worst_seconds=2160,forecast='12 truth caps720s +24 controls at twice981 maximum ~57s; stop before any cap would exceed1800s',menu_timing='50 seeded wrong real-menu entries each on plants0,1 at chosen shape;984003000+i; no trie'))
 price('STAGE1',36,22,1800,nominal_worst_seconds=2160,adaptive_budget_guard=True)
 prepared=[];certs=[]
 for i in range(4):
  ans=read(OLD/'generated/answers'/f'ladder1_{i}.json');ct=read(OLD/'generated/inputs'/f'ladder1_{i}.json')['ciphertext']
  alt=packet('A27',ans['source']['book'],984001000+i)
  nul,cert=null904(ct,984002000+i,ans['source']['pairs']);assert nul is not None,cert
  certs.append(cert);prepared.append((ans,ct,alt['plaintext'],nul))
 write(R/'PILOT_NULL_CERTIFICATES.json',certs);calls=[]
 for label,shape in SHAPES.items():
  for i,(ans,ct,alt,nul)in enumerate(prepared):
   true=[b[:n]for b,n in zip(ans['source']['plaintext'],shape)];wrong=[b[:n]for b,n in zip(alt,shape)]
   for kind,cipher,c in [('plant',ct,true),('wrong',ct,wrong),('null',nul,true)]:
    assert used()-start+61<1800,'pilot full cap exceeds remaining budget'
    s,h=call(f'pilot_{label}_{i}_{kind}',cipher,c,60);calls.append(s)
   clock('stage1_pilot_cell',shape=label,plant=i)
 write(R/'PILOT_SEAL.json',dict(outputs={s['name']:s['output_sha256']for s in calls},before_grading=True))
 table=[]
 for label,shape in SHAPES.items():
  recovery=0
  for i,(ans,ct,alt,nul)in enumerate(prepared):
   s=next(s for s in calls if s['name']==f'pilot_{label}_{i}_plant');h=[json.loads(x)for x in(G/'outputs'/(s['name']+'.jsonl')).read_text().splitlines()][:-1]
   recovery+=s['exhaustive']and len(h)==1 and h[0]['text']==ans['source']['plaintext']
  controls=[s for s in calls if s['name'].startswith('pilot_'+label+'_')and not s['name'].endswith('_plant')]
  table.append(dict(shape=label,letters=sum(shape),recoveries=int(recovery),wrong_keys=sum(s['hits']for s in controls if s['name'].endswith('_wrong')),null_keys=sum(s['hits']for s in controls if s['name'].endswith('_null')),control_caps=sum(not s['exhaustive']for s in controls),truth_caps=sum(not s['exhaustive']for s in calls if s['name'].startswith('pilot_'+label+'_')and s['name'].endswith('_plant'))))
 eligible=[s for s in table if s['recoveries']>=3 and s['wrong_keys']==s['null_keys']==s['control_caps']==0]
 chosen=min(eligible,key=lambda s:(s['letters'],s['shape']!='SHAPE981'))if eligible else None
 write(R/'PILOT984.json',dict(table=table,chosen=chosen,seconds=used()-start));assert chosen,'no usable shape'
 shape=SHAPES[chosen['shape']];m=menus()['A27_real'];timing=[]
 for i in range(2):
  for j,mi in enumerate(random.Random(984003000+i).sample(range(len(m)),50)):
   assert used()-start+61<1800
   s,h=call(f'timing_{i}_{j:02d}_m{mi}',prepared[i][1],crib(m[mi],shape),60);timing.append(dict(plant=i,menu_index=mi,**s))
 write(R/'TIMING_SEAL.json',dict(outputs={s['name']:s['output_sha256']for s in timing},before_grading=True))
 assert all(s['status']=='EMPTY'for s in timing),'timing wrong key or cap'
 times=[s['wall_seconds']for s in timing]
 write(R/'WRONG_MENU_TIMING.json',dict(calls=100,seconds=times,mean=sum(times)/len(times),median=sorted(times)[50],maximum=max(times),keys=sum(s['hits']for s in timing),caps=sum(not s['exhaustive']for s in timing),trie_used=False,shape=chosen['shape']))
 clock('stage1_checkpoint',shape=chosen['shape'],seconds=used()-start)
if __name__=='__main__':main()
