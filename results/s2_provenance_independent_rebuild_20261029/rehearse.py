#!/usr/bin/env python3
import json,random,hashlib
from scipy.stats import binomtest
from controls import fixture,validate
from rebuild import classify,clock,OUT
from audit import aggregate,compare
clock('rehearsal start')
# Same legal physical return pattern under two different supplied source histories.
base=[0,0,0,0,0,0];other=[0,1,0,0,0,0]
u=[1,2,3,4,0];v=[1,2,4,3,0]
def make(copied):
 ev=[dict(body=i,at=2,source=50,phrase=0,tokens=[0,0,0,0]) for i in (0,1)] if copied else []
 return classify(fixture(base,other,ev,actions=[u,v]))
bg=make(False);cp=make(True);validate(bg);validate(cp)
assert bg['S2']==cp['S2'] and bg['S2']>0
assert sum(v for k,v in bg['counts'].items() if k.endswith('|B'))==bg['S2']
assert sum(v for k,v in cp['counts'].items() if k.endswith('|A'))==cp['S2']
# Matched zero-S2 comparator produces equal total gaps for both attribution plants.
zero=classify(fixture([0,0],[0,1]));assert zero['S2']==0
rng=random.Random(264000000);success=0
for r in range(2048):
 groups=[rng.randrange(32) for _ in range(32)]
 def stat(z):
  total=sum(z['S2']-zero['S2'] for _ in groups)
  return sum(sum(v for k,v in z['counts'].items() if k.endswith('|B')) for _ in groups)/total if total>0 else None
 success+=stat(bg)>=.8 and stat(cp)<=.2
lower=binomtest(success,2048,alternative='greater').proportion_ci().low
assert success/2048>=.8 and lower>=.8
# Synthetic historical-shaped target; exercise comparator on altered valid science.
cmap={'A':'copied_aligned','M':'copied_misaligned','O':'one_copied','B':'background'};rmap={'R2':'R2','R3':'R3','different_reader':'chance'}
def historic(z):
 d={k:z[k] for k in ('id','trial','control','S2','language','mechanism','source_level')}
 for key,old in [('counts','counts'),('early','early'),('last','last_eighth')]:d[old]={rmap[k.split('|')[0]]+'|'+cmap[k.split('|')[1]]:v for k,v in z[key].items()}
 d['eligible']=[]
 for row in z['opportunities']:
  i,j,t,lag,cl,rel,ri,rj,ctx,bi,bj,oi,oj=row[:13]
  d['eligible'].append(dict(i=i,j=j,t=t,lag=lag,copy=cmap[cl],relation=rmap.get(rel),same_read=ri==rj,same_context=ctx,be_i=bi,be_j=bj,be_overwrote_copy_i=oi,be_overwrote_copy_j=oj,fixed=row[13],same_letter=row[14]))
 return d
h=historic(bg);assert compare([bg],[h])==[];assert aggregate([bg])
faults=[]
for typ in ('wrong_class','wrong_context','wrong_tag','missing','duplicate','truncated','altered_scientific'):
 x=json.loads(json.dumps(h));e=x['eligible']
 if typ=='wrong_class':e[0]['copy']='copied_aligned'
 elif typ=='wrong_context':e[0]['same_context']=not e[0]['same_context']
 elif typ=='wrong_tag':e[0]['relation']='R3' if e[0]['relation']!='R3' else 'R2'
 elif typ=='missing':e.pop()
 elif typ=='duplicate':e.append(e[0].copy())
 elif typ=='truncated':del e[0]['copy']
 else:x['S2']+=1
 digest=hashlib.sha256(json.dumps(x).encode()).hexdigest()
 try:bad=bool(compare([bg],[x]))
 except (KeyError,IndexError,AssertionError):bad=True
 assert bad,typ;faults.append([typ,digest])
receipt={'physical_matched_S2':bg['S2'],'background_share':1,'copied_aligned_share':1,'paired_gap':bg['S2'],'replicates':2048,'successes':success,'one_sided_95_lower':lower,'zero_gap':None,'limitations':'Identical tiny groups resampled; confirms accounting and threshold on these deliberately easy physical fixtures, not population power.','comparator_valid_science_faults':faults,'aggregate_reader':'passed on synthetic fixture'}
(OUT/'REHEARSAL.json').write_text(json.dumps(receipt,indent=2)+'\n');clock('rehearsal checkpoint');print(json.dumps(receipt))
