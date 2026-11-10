"""Independent serialized-packet replay, without importing model/encoder helpers."""
from ag1244_common import *

def audit_packet(c):
 result=read(ROOT/c['output']['path']);packet=ROOT/result['input']['path'];assert pin(packet)==result['input'];it=iter(packet.read_text().split())
 def integers(n):return [int(next(it))for _ in range(n)]
 assert integers(1)==[1238];lens=integers(9);assert lens==[98,102,117,101,136,123,118,119,113]
 nvar=integers(1)[0];cap=float(next(it));mode,variant=integers(2);names=integers(83);initial=integers(nvar);grid=[integers(n)for n in lens];ct=[integers(n)for n in lens];x=read(ROOT/c['input']['path'])
 assert cap==c['budget']and mode==0 and variant==1 and names==[-1]*83 and ct==x['ct']
 expected=[-1]*nvar
 if c['rung']!='R':
  for b,row in enumerate(x['OT12']):
   assert len(row)==12
   for t,v in enumerate(row):
    cl=grid[b][t];assert expected[cl]in(-1,v);expected[cl]=v
 assert initial==expected
 # The remaining fields are only the numeric actions and copied-word model.
 model_tail=list(it);return dict(case=c['label'],rung=c['rung'],ciphertext_cells=sum(lens),supplied_card_names=0,supplied_literal_classes=sum(v>=0 for v in initial),expected_literal_rule='NONE'if c['rung']=='R'else'OT12_ONLY',numeric_model_sha256=hashlib.sha256(' '.join(model_tail).encode()).hexdigest(),input=result['input'],status='PASS')

def verify(c,single=False):
 result=read(ROOT/c['output']['path']);assert pin(ROOT/c['output']['path'])==c['output']
 if result['status']!='SAT':return dict(case=c['label'],status=result['status'],SAT=False)
 packet=ROOT/result['input']['path'];assert pin(packet)==result['input'];it=iter(packet.read_text().split())
 def integers(n):return [int(next(it))for _ in range(n)]
 assert integers(1)==[1238];lens=integers(9);nvar=int(next(it));cap=float(next(it));mode,variant=integers(2);supplied=integers(83);initial=integers(nvar);grid=[integers(n)for n in lens];ct=[integers(n)for n in lens];sites=[];perms=[]
 for _ in range(27):sites+=integers(1);perms.append(integers(83))
 nw=integers(1)[0];windows=[integers(5)for _ in range(nw)];assert next(it,None)is None
 sig=result['sigma'];z=result['latent'];assert sorted(sig)==list(range(83));assert list(map(len,z))==lens
 values={}
 for b,row in enumerate(z):
  for t,v in enumerate(row):
   assert 0<=v<27;cl=grid[b][t];assert cl not in values or values[cl]==v;values[cl]=v
 for cl,v in enumerate(initial):assert v<0 or values[cl]==v
 if mode:assert sig==supplied
 anchors=[];cells=0
 for b,row in enumerate(z):
  h=list(range(83))
  for t,v in enumerate(row):
   if (b,t)in((5,54),(7,58)):anchors.append((h.copy(),v))
   assert sig[h[sites[v]]]==ct[b][t];cells+=1;h=[h[q]for q in perms[v]]
 assert cells==1027;assert anchors[0][1]==anchors[1][1]
 if single:assert anchors[0][0][sites[anchors[0][1]]]==anchors[1][0][sites[anchors[1][1]]]
 else:assert anchors[0][0]==anchors[1][0]
 for a,s,b,t,n in windows:assert z[a][s:s+n]==z[b][t:t+n]
 # Independently render the frozen ENDING1 surface rule for searched packets.
 roles=[0,1,2,3,4,5,6,5,8];surface=[]
 for b,row in enumerate(z):
  rr=row.copy();start=49
  while start<len(rr):
   if row[start]==26:start+=1;continue
   stop=start+1
   while stop<len(row)and row[stop]!=26:stop+=1
   rr[stop-1]=(row[stop-1]+roles[b])%26;start=stop
  surface.append(rr)
 assert surface==result['plaintext'];assert ct==read(ROOT/c['input']['path'])['ct']
 return dict(case=c['label'],SAT=True,status='PASS',cells=cells,cap=cap,variant=variant,single_card=single,input=result['input'],output=c['output'],source='Independent parser uses only serialized numeric model, class grid, literal key and returned latent/surface text; no model.py action, encode, render, legal or replay function.')

def main():
 clock('independent_serialized_replay');seals=[(R/'GATE_OUTPUT_SEAL1244.json',False)]
 for path in sorted(R.glob('TAIL_SEAL_*_1244.json')):
  roundno=path.name.split('_')[2];f=read(R/f'TAIL_FREEZE_{roundno}_1244.json');seals.append((path,f['single_card']))
 rows=[];inputs=[]
 for path,single in seals:
  for c in read(path)['outputs']:inputs.append(audit_packet(c));rows.append(verify(c,single))
 assert len({x['numeric_model_sha256']for x in inputs})==1
 dump('INPUT_AUDIT1244',dict(utc=utc(),rows=inputs,status='PASS',scope='Post-output serialization verification only; no solver rerun, new input, changed grade or recovery credit. Every unknown-search packet has zero supplied names; only gate packets have the declared OT12 literal values.'))
 dump('INDEPENDENT_REPLAY1244',dict(utc=utc(),rows=rows,SATs=sum(r['SAT']for r in rows),cells=sum(r.get('cells',0)for r in rows),status='PASS',gate_credit='Verification only; no rerun, new selection or changed success rule.'))
if __name__=='__main__':main()
