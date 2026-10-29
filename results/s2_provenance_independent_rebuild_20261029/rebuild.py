#!/usr/bin/env python3
"""Step 264 synthetic packet S2 reconstruction; serial, emit then update."""
import os
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[v]='1'
import sys,json,hashlib,time,datetime,collections,itertools
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2]; OUT=Path(__file__).resolve().parent; GEN=OUT/'generated'
sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT/'results/joint_corner_encoder_20261029'))
from physical import Machine
INPUT=Path('/Users/vycdev/code/NoitaEyePuzzle/results/joint_corner_encoder_20261029/generated/pilot_packets.jsonl')
SCORES=INPUT.with_name('pilot_scores.jsonl')
START=datetime.datetime.fromisoformat('2026-10-29T19:12:53+00:00')
def clock(s):
 now=datetime.datetime.now(datetime.timezone.utc); elapsed=(now-START).total_seconds(); assert elapsed<10800
 with (OUT/'CLOCK.jsonl').open('a') as f: f.write(json.dumps(dict(stage=s,utc=now.isoformat(),elapsed=elapsed,remaining=10800-elapsed))+'\n')
def pin(p):
 b=p.read_bytes();return {'path':str(p),'size':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def auth():
 manifest=json.loads((ROOT/'results/joint_corner_encoder_20261029/GENERATED_MANIFEST.json').read_text())['files']; protocol=json.loads((ROOT/'results/s2_provenance_attribution_20261029/PROTOCOL.json').read_text())
 out=[]
 for p,pr in zip((INPUT,SCORES),protocol['inputs']):
  x=pin(p); m=next(z for z in manifest if z['path']==str(p)); assert x['size']==m['bytes']==pr['bytes'] and x['sha256']==m['sha256']==pr['sha256'];out.append(x)
 for p in (ROOT/'results/joint_corner_encoder_20261029/physical.py', ROOT/'results/joint_corner_encoder_20261029/physical214.py'):
  x=pin(p); z=next(t for t in protocol['code_pins'] if (ROOT/t['path'])==p);assert x['sha256']==z['sha256'] and x['size']==z['bytes'];out.append(x)
 return out
def trace(q):
 k=q['key']; n=len(k['deck']); a=len(k['read']); pi=k.get('pi',list(range(a))); m=Machine(k); alltr=[]
 for seq,cipher in zip(q['pt'],q['S']):
  deck=np.array(k['deck'],dtype=np.int16); loc=np.argsort(deck); h=[a]*k.get('H',0); ds=[]; hs=[]; us=[]; readers=[]
  for letter,expected in zip(seq,cipher):
   r=k['read'][pi[letter]]; assert deck[r]==expected
   assert loc[expected]==r and [x for x in range(a) if k['read'][pi[x]]==loc[expected]]==[letter]
   U=np.asarray(m.action(h,pi[letter]),dtype=np.int16);assert len(U)==n
   ds.append(deck.copy());hs.append(tuple(h));us.append(U);readers.append(r)
   deck=deck[U]; inv=np.argsort(U);loc=inv[loc];assert np.array_equal(deck[loc],np.arange(n))
   if h:h=h[1:]+[pi[letter]]
  assert len(seq)==len(cipher);alltr.append((ds,hs,us,readers))
 return alltr
def provenance(q):
 prov=[[None]*len(x) for x in q['pt']]; be=[[False]*len(x) for x in q['pt']]; over=[[False]*len(x) for x in q['pt']]; expected=[[None]*len(x) for x in q['pt']]
 for e in q['baseline_events']:
  for offset,x in enumerate(e['tokens']):
   i=e['body'];t=e['at']+offset;prov[i][t]=(e.get('phrase',0),e['source']+offset);expected[i][t]=x
 for e in q['edits']:
  for i in e['members']:
   for offset,x in enumerate(e['tokens']):
    t=e['at']+offset;over[i][t]|=prov[i][t] is not None;be[i][t]=True;prov[i][t]=None;expected[i][t]=x
 for i,seq in enumerate(q['pt']):
  for t,x in enumerate(seq): assert expected[i][t] is None or expected[i][t]==x
 if 'copy' in q:assert sum(x is not None for seq in prov for x in seq)==q['copy']['copied_tokens']
 return prov,be,over
def classify(q):
 tr=trace(q);p,be,over=provenance(q);cnt=collections.Counter();early=collections.Counter();late=collections.Counter(); rows=[];pairs=[];n=len(q['key']['deck'])
 for i,j in itertools.combinations(range(len(q['pt'])),2):
  end=min(len(q['S'][i]),len(q['S'][j]));d=next((t for t in range(end) if q['S'][i][t]!=q['S'][j][t]),end)
  if not 0<d<end:continue
  count=0
  for t in range(d+1,min(end,d+33)):
   di,hi,ui,ri=(tr[i][0][t],tr[i][1][t],tr[i][2][t],tr[i][3][t]); dj,hj,uj,rj=(tr[j][0][t],tr[j][1][t],tr[j][2][t],tr[j][3][t]);equal=di[ri]==dj[rj]
   a,b=p[i][t],p[j][t]; cl=('A' if a==b else 'M') if a is not None and b is not None else ('O' if (a is None)!=(b is None) else 'B')
   delta=np.argsort(di)[dj]; assert (delta[rj]==ri)==equal
   dp=np.argsort(ui)[delta[uj]]; assert np.array_equal(dp,np.argsort(di[ui])[dj[uj]])
   fixed=int(np.count_nonzero(delta==np.arange(n)));same_deck=np.array_equal(di,dj)
   rel=None
   if equal:
    assert delta[rj]==ri
    same_deck=np.array_equal(di,dj);same_reader=ri==rj
    assert not same_deck or same_reader
    rel='R2' if same_deck and hi==hj else 'R3' if same_reader else 'different_reader'
    assert (rel!='R3' or delta[rj]==rj) and (rel!='different_reader' or delta[rj]!=rj)
    tag=rel+'|'+cl;cnt[tag]+=1;count+=1
    if t-d<=8:early[tag]+=1
    if t-d>=29:late[tag]+=1
   rows.append([i,j,t,t-d,cl,rel,ri,rj,hi==hj,be[i][t],be[j][t],over[i][t],over[j][t],fixed,q['pt'][i][t]==q['pt'][j][t],same_deck,a,b])
  pairs.append([i,j,d,count])
 if 'values' in q:
  old=q['values']['rows'];assert pairs==[[x['i'],x['j'],x['divergence'],x['count']] for x in old];assert sum(cnt.values())==q['values']['S2']
 return dict(id=q['id'],trial=q['trial'],control=q.get('control',False),language=q.get('language'),mechanism=q.get('mechanism'),source_level=q.get('source_level'),S2=sum(cnt.values()),counts=dict(cnt),early=dict(early),last=dict(late),pairs=pairs,opportunities=rows)
def packet_rows():
 with INPUT.open() as f:
  for line in f:yield json.loads(line)
def run(mode):
 clock('before '+mode); pins=auth(); packets=list(packet_rows()); assert len(packets)==384
 identities=[(q['id'],q['trial'],q['control']) for q in packets];assert len(set(identities))==384
 (GEN/'input_pins.json').write_text(json.dumps({'inputs':pins,'identities':identities},indent=2)+'\n')
 if mode=='pilot':
  selected={}
  for q in packets:
   selected.setdefault((q['id'],q['control'],q['language']),q)
  assert len(selected)==24; packets=list(selected.values())
 start=time.monotonic(); target=GEN/(mode+'.jsonl')
 with target.open('w') as f:
  for j,q in enumerate(packets):
   z=classify(q);f.write(json.dumps(z,separators=(',',':'))+'\n')
   if (j+1)%8==0:print(mode,j+1,round(time.monotonic()-start,2),flush=True)
 elapsed=time.monotonic()-start; print('elapsed',elapsed,flush=True);clock('after '+mode)
if __name__=='__main__':run(sys.argv[1])
