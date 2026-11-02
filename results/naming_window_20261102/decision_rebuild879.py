"""Separate count-to-label implementation; consumes serialized rows, not table primitives."""
from common879 import *
from scipy.stats import beta,binom

def rebuild(part):
 stage='pilotA'if part=='A'else'confirmation';records=[r for p in sorted((G/stage).glob('part*/rows.jsonl'))for r in lines(p)]
 groups=collections.defaultdict(dict)
 for r in records:groups[r['id']][r['trial']]=r
 sel=read(D/'SELECTION.json')['selected']
 def rate(a,e):return sum(bool(r[e])for r in groups[a].values())/len(groups[a])
 def paired(a,b,event):
  left=groups[a];right=groups[b];wins=losses=0
  for trial in set(left).intersection(right):
   wins+=bool(left[trial][event])and not right[trial][event]
   losses+=bool(right[trial][event])and not left[trial][event]
  return float(binom.sf(wins-1,wins+losses,.5))if wins+losses else 1.
 def low(a,b):
  k=sum(bool(r['LATE5'])for r in groups[a].values());n=len(groups[a]);j=sum(bool(r['LATE5'])for r in groups[b].values());m=len(groups[b])
  U=beta.ppf(.999,k+1,n-k)if k<n else 1.;L=beta.ppf(.001,j,m-j+1)if j else 0.
  return U<L/4
 alloc=read(D/'ALLOCATION.json')
 if not alloc[part+'_powered']:return'UNPOWERED'
 if part=='A':
  for F in [0,1]:
   for text in ['SB3L','FSL']:
    if rate(f'A{F}W0_'+text,'LATE5')>=rate(f'A{F}W1_'+text,'LATE5')/2:return'TAPE_ONLY'
  for F in [0,1]:
   for text in ['SB3L','FSL']:
    a=f'A{F}K1_'+text;b=f'A{F}W1_'+text
    if min(rate(a,'LATE5')-rate(b,'LATE5')/2,rate(a,'CMm5')-rate(b,'CMm5')/2)>=0 and paired(a,f'A{F}K0_'+text,'LATE5')<.002 and paired(a,a+'_NULL','LATE5')<.002:return'K_SUFFICES'
  if all(low(f'A{F}K1_'+t,f'A{F}W1_'+t)for F in [0,1]for t in ['SB3L','FSL']):return'W_NEEDED'
  return'TAPE_MIXED'
 if not alloc['reachable']:return'DELAY_CANNOT_REACH'
 escapes=[]
 for cell in sel:
  for text in ['SB3L','FSL']:
   a=cell+'_'+text;b='G3W3_'+text
   if rate(a,'LATE5')>=rate(b,'LATE5')/2 and rate(a,'CMm5')>=rate(b,'CMm5')/2 and paired(a,a+'_NULL','LATE5')<.002:
    escapes.append(a)
    if rate(a,'JOINT51')>=4*rate(b,'JOINT51')and paired(a,b,'JOINT51')<.002:return'ESCAPES_JOINT'
 if escapes:return'ESCAPES'
 if all(low(c+'_'+t,'G3W3_'+t)for c in sel for t in ['SB3L','FSL']):return'DELAY_NEEDED'
 return'DELAY_MIXED'
if __name__=='__main__':
 checkpoint('decision_rebuild_before');z={p:rebuild(p)for p in ['A','B']}
 for p,label in z.items():assert label==read(D/('VERDICT_'+p+'.json'))['label']
 write(D/'DECISION_REBUILD.json',dict(passed=True,labels=z,independent_count_to_label=True));checkpoint('decision_rebuild_complete',labels=z)
