"""Frozen one-worker reference driver and held-out power gates for puzzle plants."""
from pq1274_common import *
import argparse
import numpy as np
PHASE={'pilot':1,'standin':2,'main':3}
ASTATS=['primary','raw16','leave_E1_W1_out']
def prefix(phase,law,lang,model,start):return G/f'{phase}_{law}_{lang}_{model}_{start}'
def batch(phase,law,lang,model,count,start=0):
 clock('batch_before',phase=phase,law=law,lang=lang,model=model,count=count,start=start)
 pre=prefix(phase,law,lang,model,start);begin=time.monotonic();args=[str(G/'native'),str(G/f'corpus_{lang}.txt'),str(pre),str(LAWS.index(law)),str(int(lang=='fi')),str(MODELS.index(model)),str(PHASE[phase]),str(count),str(start)]
 with (G/'outputs'/f'{pre.name}.log').open('w') as f:subprocess.run(args,stdout=f,stderr=subprocess.STDOUT,check=True,timeout=min(300,max(1,8600-(dt.datetime.now(dt.timezone.utc)-START).total_seconds())))
 a=np.fromfile(str(pre)+'.bin',dtype='<u2').reshape(-1,6);assert len(a)==count
 assert all(int(a[:,i].max())<=d for i,d in enumerate([80,576,64,80,576,64]))
 validate_sample(Path(str(pre)+'_sample.json'))
 clock('batch_checkpoint',phase=phase,law=law,lang=lang,model=model,count=count,start=start,seconds=time.monotonic()-begin)

def validate_sample(path):
 s=read(path);p,d,u,c=s['plaintext'],s['deck'],s['moves'],s['ciphertext'];law=LAWS[s['law']]
 assert physical(p,d,u)==c and encode(p,d,u)==c
 assert all(lcp(p[i],p[j])==l and lcp(c[i],c[j])==l for i,j,l in PAIRS)
 assert all(sorted(v)==list(range(N)) for v in u) and sorted(d)==list(range(N))
 assert all(u[a][3*b]!=3*a for a in range(A) for b in range(A))
 assert statistic(c)==s['statistics'][:3]
 assert statistic(p)==s['statistics'][3:]
 if law!='C0nd':
  ts=[[(v-1)%N for v in row] for row in u];assert ts[0]==list(range(N))
  if law=='L1249':
   ns=dict(globals());defs(G/'frozen/tc2_1165_models.py',{'defect'},ns)
   assert all(ns['defect'](t) in (0,2) for t in ts)
  else:assert all(sum(i!=v for i,v in enumerate(t))==int(law[1:]) for t in ts[1:])
 return dict(path=pin(path),law=law,physical=True,source_tree=True,legal_key=True)

def collect(phase,law,lang,model):
 files=sorted(G.glob(f'{phase}_{law}_{lang}_{model}_*.bin'),key=lambda p:int(p.stem.rsplit('_',1)[1]));assert files
 a=np.concatenate([np.fromfile(p,dtype='<u2').reshape(-1,6) for p in files])
 return a

def aggregate(phase,law,lang,model):
 paths=sorted(G.glob(f'{phase}_{law}_{lang}_{model}_*_aggregate.json'));ss=[read(p) for p in paths]
 return dict(N=sum(s['N'] for s in ss),curve=np.asarray([s['curve'] for s in ss],dtype=np.uint64).sum(axis=0),agree=np.asarray([[r['agree'] for r in s['pairs']] for s in ss],dtype=np.uint64).sum(axis=0),same=np.asarray([[r['same_agree'] for r in s['pairs']] for s in ss],dtype=np.uint64).sum(axis=0),letters=np.asarray([[r['letters'] for r in s['pairs']] for s in ss],dtype=np.uint64).sum(axis=0))
def pvalue(vals,x,tail):return (1+int(np.count_nonzero(vals>=x if tail=='upper' else vals<=x)))/(len(vals)+1)
def placement(a,x,factor,two=False):
 lo=pvalue(a,x,'lower');hi=pvalue(a,x,'upper');p=min(1,2*min(lo,hi)) if two else hi
 return dict(observed=int(x),N=len(a),lower=lo,upper=hi,raw_p=p,corrected_p=min(1,factor*(min(lo,hi) if two else hi)),correction='factor includes both tails' if two else 'upper',reference_mean=float(a.mean()),central95=[int(v) for v in np.quantile(a,[.025,.975],method='inverted_cdf')],histogram={str(int(v)):int(n) for v,n in zip(*np.unique(a,return_counts=True))})

def pilot():
 clock('stage2_pilot_before');plan=read(R/'PROTOCOL.json');na=plan['A']['N'];nb=plan['B']['N']
 for lang,model in itertools.product(('en','fi'),('P','T1','T2','T4')):batch('pilot','C0nd',lang,model,na)
 for lang,model in itertools.product(('en','fi'),('T2','T6')):
  for start in range(0,nb,4096):batch('pilot','L1249',lang,model,4096,start)
 for lang,model in itertools.product(('en','fi'),('T2','T4','T6')):batch('standin','L1249',lang,model,10)
 rowsa=[];rowsb=[]
 for lang in ('en','fi'):
  stand=collect('standin','L1249',lang,'T4')[:,0];references={m:collect('pilot','C0nd',lang,m)[:,0] for m in ('P','T1','T2','T4')}
  held=[dict(index=i,value=int(v),corrected_ps={m:min(1,24*pvalue(ref,v,'upper')) for m,ref in references.items()}) for i,v in enumerate(stand)]
  rowsa.append(dict(language=lang,heldout=held,successes=sum(all(p<.01 for p in h['corrected_ps'].values()) for h in held)))
  for model,refmodel in [('T2','T6'),('T6','T2')]:
   ref=collect('pilot','L1249',lang,refmodel)[:,0];stand=collect('standin','L1249',lang,model)[:,0]
   held=[dict(index=i,value=int(v),**placement(ref,v,84,True)) for i,v in enumerate(stand)]
   # Histograms retained once per reference, not ten duplicate copies.
   hist=held[0]['histogram']
   for h in held:h.pop('histogram')
   rowsb.append(dict(language=lang,standin_model=model,reference_model=refmodel,reference_histogram=hist,heldout=held,successes=sum(h['corrected_p']<.01 for h in held)))
 pa=all(r['successes']>=8 for r in rowsa);pb=all(r['successes']>=8 for r in rowsb)
 dump('PILOT',dict(A_passed=pa,B_passed=pb,A_rows=rowsa,B_rows=rowsb,packets=8*na+4*nb+60,rule='Each test proceeds only on its own >=8/10 in every required arm and language. A requires each heldout to reject ALL four free-move text models; B both q directions separately.',eye_placements_computed=False))
 clock('stage2_checkpoint',A_passed=pa,B_passed=pb,A_successes=[r['successes'] for r in rowsa],B_successes=[r['successes'] for r in rowsb])

def main():
 clock('stage3_main_before');p=read(R/'PILOT.json');plan=read(R/'PROTOCOL.json');done=[]
 if p['A_passed']:
  for lang,model in itertools.product(('en','fi'),('P','T1','T2','T4')):batch('main','C0nd',lang,model,plan['A']['N'])
  done.append('A')
 if p['B_passed']:
  for law,lang,model in itertools.product(('L1249','W4','W8'),('en','fi'),MODELS):
   for start in range(0,plan['B']['N'],4096):batch('main',law,lang,model,4096,start)
  done.append('B')
 dump('MAIN_STATUS',dict(completed=done,A_status='MEASURED' if 'A'in done else 'STOPPED_UNPOWERED',B_status='MEASURED' if 'B'in done else 'STOPPED_UNPOWERED',A_blocker=None if 'A'in done else 'Frozen one-sided pilot below8/10 in a required language',B_blocker=None if 'B'in done else 'Frozen two-sided pilot below8/10 in a required arm/language'))
 clock('stage3_reference_checkpoint',completed=done)
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['pilot','main']);a=ap.parse_args();globals()[a.mode]()
