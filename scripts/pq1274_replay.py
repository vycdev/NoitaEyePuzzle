"""Independent scalar replay and exact portable-RNG replay of puzzle plants."""
from pq1274_common import *
import types
import numpy as np

class PortableRandom:
 """Unbiased bounded SplitMix64, checked against the C++ packet generator."""
 def __init__(self,seed):self.state=seed
 def next(self):
  mask=(1<<64)-1;self.state=(self.state+0x9e3779b97f4a7c15)&mask;z=self.state
  z=((z^(z>>30))*0xbf58476d1ce4e5b9)&mask;z=((z^(z>>27))*0x94d049bb133111eb)&mask
  return z^(z>>31)
 def randrange(self,n):
  t=((1<<64)-n)%n
  while True:
   x=self.next()
   if x>=t:return x%n
 def shuffle(self,v):
  for i in range(len(v)-1,0,-1):
   j=self.randrange(i+1);v[i],v[j]=v[j],v[i]
 def choice(self,v):return v[self.randrange(len(v))]
 def sample(self,v,n):
  v=list(v)
  for i in range(n):
   j=i+self.randrange(len(v)-i);v[i],v[j]=v[j],v[i]
  return v[:n]

def independent_stats(ct):
 values=[0,0,0]
 for i,j,l in PAIRS:
  bits=[int(a==b) for a,b in zip(ct[i][l:l+16],ct[j][l:l+16])]
  values[1]+=sum(bits)
  if (i,j,l) in DEDUP:
   values[0]+=sum(bits)
   if (i,j)!=(0,1):values[2]+=sum(bits)
 return values

def run():
 clock('replay_before');plan=read(R/'PROTOCOL.json')
 for p in plan['code_pins']:assert pin(ROOT/p['path'])==p
 for k in ('source_pin','alias_pin','stage0_pin'):assert pin(ROOT/plan[k]['path'])==plan[k]
 corp=corpora();ns=dict(globals());ns['random']=types.SimpleNamespace(Random=PortableRandom)
 for name,ff in [('kc1152_models.py',{'readers','banks'}),('tc2_1165_models.py',{'defect','endpoint','legal','pulls','uniform_key'}),('wd1259_model.py',{'wide_local','wide_legal','wide_key'}),('ws1262_common.py',{'key'})]:defs(G/'frozen'/name,ff,ns)
 # Use the actual1272 source function with only the probability threshold
 # generalized. This is separate from the native implementation.
 code=(ROOT/'scripts/pd1272_controls.py').read_text();tree=ast.parse(code)
 func=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='source')
 code=ast.unparse(func).replace('rng.randrange(8) == 0','rng.randrange(8) < source_q')
 ns['NODES']=[(2,[(0,1,2),(3,4,5,6,7,8)]),(5,[(3,),(4,6,7,8),(5,)]),(9,[(4,),(6,7,8)]),(20,[(6,),(7,),(8,)]),(24,[(0,),(1,),(2,)])]
 exec(compile(code,'pinned1272-source','exec'),ns)
 samples=[];packets=0;aggregate_checks=0
 for f in sorted(G.glob('*_sample.json')):
  if not f.name.startswith(('pilot_','standin_','main_')):continue
  pre=f.name[:-len('_sample.json')];phase,law,lang,model,start=pre.split('_');start=int(start)
  s=read(f);ns['source_q']=0 if model=='P' else int(model[1:])
  pt=ns['source'](corp[lang][start%2],s['source_seed'],'P' if model=='P' else 'T')
  d,u,_=ns['key'](law,s['key_seed'])
  assert pt==s['plaintext'],('SOURCE',pre)
  assert d==s['deck'] and [list(v) for v in u]==s['moves'],('KEY',pre)
  ct=physical(pt,d,u);assert ct==s['ciphertext']
  a=np.fromfile(G/(pre+'.bin'),dtype='<u2').reshape(-1,6)
  assert independent_stats(ct)==a[0,:3].tolist() and independent_stats(pt)==a[0,3:].tolist()
  agg=read(G/(pre+'_aggregate.json'));assert len(a)==agg['N']
  sums=[0,0,0];letters=[0,0,0]
  for z,(i,j,l) in enumerate(PAIRS):
   r=agg['pairs'][z];n=sum(r['agree'][l:l+16]);h=sum(r['letters'][l:l+16]);sums[1]+=n;letters[1]+=h
   assert all(0<=s<=e<=len(a) and s<=h<=len(a) for s,e,h in zip(r['same_agree'],r['agree'],r['letters']))
   if (i,j,l) in DEDUP:
    sums[0]+=n;letters[0]+=h
    if (i,j)!=(0,1):sums[2]+=n;letters[2]+=h
  assert sums==[int(v) for v in a[:,:3].sum(axis=0)]
  assert letters==[int(v) for v in a[:,3:].sum(axis=0)]
  assert sums==[sum(row[k] for row in agg['curve'][:16]) for k in range(3)]
  packets+=len(a);aggregate_checks+=6;samples.append(dict(phase=phase,law=law,language=lang,model=model,start=start,source_exact=True,key_exact=True,physical=True))
 # Independent integer histogram tails reproduce all main placements.
 main=read(R/'MAIN.json');pchecks=0
 for r in main['A_rows']+main['B_rows']:
  hist={int(k):v for k,v in r['histogram'].items()};n=sum(hist.values());x=r['observed'];low=(1+sum(v for k,v in hist.items() if k<=x))/(n+1);high=(1+sum(v for k,v in hist.items() if k>=x))/(n+1)
  assert n==r['N'] and low==r['lower'] and high==r['upper']
  cp=min(1,84*min(low,high)) if 'law' in r else min(1,24*high)
  assert cp==r['corrected_p'];pchecks+=1
 # All tie cells come from the earlier public masks, rather than the new
 # direct-label counter; probabilities are recomputed from their raw counts.
 old=read(ROOT/'results/postdiv_1272_20261110/EYE.json')['agreements'];ties=read(R/'TIES.json')['cells']
 assert [(c['i'],c['j'],c['t']) for c in old]==[(c['i'],c['j'],c['position']) for c in ties]
 for c in ties:
  k=sum(r['same_and_agree'] for r in c['models']);n=sum(r['agree'] for r in c['models'])
  assert c['probability']==k/n and c['mixture_same_and_agree']==k and c['mixture_agree']==n
 # Replay one odd-index packet per law: every ordinary batch starts at an
 # even index, so this additionally checks alternating the second source book.
 odd=[]
 for law in LAWS:
  clock('odd_replay_batch_before',law=law)
  pre=G/f'odd_replay_{law}';model='T4';li=LAWS.index(law)
  subprocess.run([str(G/'native'),str(G/'corpus_en.txt'),str(pre),str(li),'0','4','3','1','1'],check=True,timeout=30)
  s=read(Path(str(pre)+'_sample.json'));ns['source_q']=4
  pt=ns['source'](corp['en'][1],s['source_seed'],'T');d,u,_=ns['key'](law,s['key_seed']);assert pt==s['plaintext'] and d==s['deck'] and [list(v) for v in u]==s['moves'];assert physical(pt,d,u)==s['ciphertext']
  a=np.fromfile(G/f'main_{law}_en_T4_0.bin',dtype='<u2').reshape(-1,6);assert a[1].tolist()==s['statistics']
  odd.append(dict(law=law,index=1,second_book_exact=True,original_main_scalar_exact=True))
  clock('odd_replay_batch_checkpoint',law=law)
 clocks=[json.loads(line) for line in (R/'CLOCK.jsonl').read_text().splitlines()]
 dump('REPLAY',dict(passed=True,reference_and_standin_packets=packets,exact_portable_rng_source_key_physical_samples=len(samples),aggregate_sum_checks=aggregate_checks,main_pvalue_checks=pchecks,tie_cells=len(ties),odd_index_second_book_replays=odd,all_clocks_below_limit=all(c['charged_awake_seconds']<9000 for c in clocks),minimum_free_bytes=min(c['free_bytes'] for c in clocks),samples=samples,scope='Native sampling exactly reproduces the pinned1272 text builder and1262 endpoint builders under the same portable unbiased random stream. Counts/aggregate sums/p-values/tie ratios replay independently; no Eye key fit or decoder.'))
 clock('replay_checkpoint',packets=packets,physical_samples=len(samples),pvalues=pchecks,ties=len(ties))

if __name__=='__main__':run()
