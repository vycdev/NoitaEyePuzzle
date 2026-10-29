#!/usr/bin/env python3
"""Independent supplied-key Hb replay and direct masked counts; no Eye input."""
import collections, hashlib, json, math, pathlib
ROOT=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/static_label_bias_20261029/generated')
OUT=pathlib.Path('results/static_bias_redteam_completion_20261029')
MASK=2**32-1
class Random:
 def __init__(self, seed): self.s=seed
 def draw(self,n):
  self.s=(self.s+0x6d2b79f5)&MASK; z=self.s
  z=((z^(z>>15))*(z|1))&MASK
  z=(z^((z+(((z^(z>>7))*(z|61))&MASK))&MASK))&MASK
  return ((z^(z>>14))&MASK)*n//2**32
def transition_rng(trial,phase,t):
 key=json.dumps([105000000,'transition',trial,phase,t],separators=(',',':')).encode()
 return Random(int.from_bytes(hashlib.sha256(key).digest()[:4],'little'))
def transform(key, data, strength, decrypt=False, trace=None, guard=True):
 readers=key['read']; sites=set(readers); favorites=set(key['favorites']); deck=key['deck'][:]; last=-1; phase=1; output=[]
 for t, value in enumerate(data):
  if guard and last>=0:
   pos=deck.index(last)
   if pos in sites:
    other=next(i for i in range(83) if i not in sites); deck[pos],deck[other]=deck[other],deck[pos]
    if trace is not None: trace["guards"]+=1
  bank=[deck[i] for i in readers]; a=bank.index(value) if decrypt else value; c=bank[a];output.append(a if decrypt else c)
  old=deck[:]
  if strength:
   deck=[old[i] for i in key['S']]; rng=transition_rng(key['trial'],phase,t)
   for left,base in key['pairs'][a]:
    rank=base-(base>left); quantile=(rank+(rng.draw(1000000000)+.5)/1000000000)/82
    candidates=[x for x in range(83) if x!=left]
    weights=[math.exp(strength*((left in sites)-(y in sites))*((deck[y] in favorites)-(deck[left] in favorites))) for y in candidates]
    target=quantile*sum(weights); right=candidates[-1]
    for y,w in zip(candidates,weights):
     target-=w
     if target<=0: right=y;break
    if trace is not None:
     trace["partners"]+=1;trace["changed"]+=right!=base
    deck[left],deck[right]=deck[right],deck[left]
  else: deck=[old[i] for i in key['actions'][a]]
  phase=(phase*1664525+a+1013904223)&MASK;last=c
 return output
def lcp(a,b):
 return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
def score(S):
 openings=[24,24,24,5,9,5,20,20,20]; bodies=[s[o:] for s,o in zip(S,openings)];counts=[collections.Counter(s) for s in bodies]; n=[len(s) for s in bodies]; N=sum(n); pooled=sum(counts,collections.Counter()); b=(83*sum(x*x for x in pooled.values())-N*N)/N
 c6=sum((166*sum(counts[i][v]*counts[j][v] for v in range(83))-2*n[i]*n[j])/N for i in range(9) for j in range(i+1,9))
 s2=0; opportunities=0
 for i in range(9):
  for j in range(i+1,9):
   d=lcp(S[i],S[j]); end=min(len(S[i]),len(S[j]));
   if 0<d<end:
    positions=range(d+1,min(d+33,end));opportunities+=len(positions);s2+=sum(S[i][t]==S[j][t] for t in positions)
 return {'b':b,'C6':c6,'S2':s2,'b_mask_lengths':n,'S2_opportunities':opportunities}
def main():
 rows=[]
 for kind,filename,identity,trials in [('biased','confirm_packets.jsonl','Hb-m20-L3',range(105200000,105200016)),('zero','pilot_packets.jsonl','BASE-m20',range(105020000,105020008))]:
  for line in (ROOT/filename).open():
   q=json.loads(line)
   if q['id']!=identity or q['trial'] not in trials: continue
   enc=[transform(q['key'],p,q['strength']) for p in q['pt']];dec=[transform(q['key'],c,q['strength'],True) for c in q['S']];s=score(q['S']);v=q['values']
   mismatch=next(([i,j] for i,(a,b) in enumerate(zip(enc,q['S'])) for j,(x,y) in enumerate(zip(a,b)) if x!=y),None)
   rows.append(dict(kind=kind,trial=q['trial'],cipher_match=enc==q['S'],first_mismatch=mismatch,roundtrip=dec==q['pt'],score=s,saved={k:v[k] for k in ('b','C6','S2')},errors={k:s[k]-v[k] for k in ('b','C6','S2')}))
 (OUT/'REPLAY_DIFF.json').write_text(json.dumps(rows,indent=2)+'\n')
 print(json.dumps({'n':len(rows),'cipher':sum(x['cipher_match'] for x in rows),'roundtrip':sum(x['roundtrip'] for x in rows),'max_errors':{k:max(abs(x['errors'][k]) for x in rows) for k in ('b','C6','S2')}}))
if __name__=='__main__':main()
