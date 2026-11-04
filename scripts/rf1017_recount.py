"""Independent saved-input parser, verdict census, physical puzzle replay."""
from rf1017_common import *
from rf1017_physical import encrypt,decode,physical_key
from rf1017_nulls import null904
from rf1017_plants import PAIRS

def packet(p):
 z=iter(p.read_text().split());N,A,B,base=[int(next(z))for _ in range(4)];cap=float(next(z));limit,mode,fault,skip,rt=[int(next(z))for _ in range(5)];domains=[[int(next(z))for _ in range(int(next(z)))]for _ in range(4)];fixed=[int(next(z))for _ in range(N)];ct=[];known=[]
 for _ in range(B):
  n,c=int(next(z)),int(next(z));ct.append([int(next(z))for _ in range(n)]);known.append([int(next(z))for _ in range(c)])
 assert not list(z);return dict(N=N,A=A,B=B,base=base,cap=cap,limit=limit,mode=mode,fault=fault,skip=skip,rt=rt,domains=domains,fixed=fixed,ct=ct,known=known)

def replay(h,d):
 A=d['A'];ct=d['ct'];assert sorted(h['q'])==list(range(83))and h['w'][2:]==[0,0]and all(0<=a<A for a in h['w'][:2]);assert encrypt('M61_A4',h['w'],h['q'],h['text'],A)==ct and decode('M61_A4',h['w'],h['q'],ct,A)==h['text'];assert all(a<0 or a==h['text'][b][t]for b,row in enumerate(d['known'])for t,a in enumerate(row));validate_framing(h['text'])
 rs,_,moves=physical_key('M61_A4',h['w'],h['q'],A);F=[list(range(83)),list(range(83))]
 for t in range(d['rt']):F=[[moves[h['text'][b][t]][p]for p in F[b]]for b in[0,1]]
 inv=[F[0].index(p)for p in range(83)];transport=F[1][inv[rs[h['text'][0][d['rt']]]]];assert(rs[h['text'][1][d['rt']]]==transport)==(ct[0][d['rt']]==ct[1][d['rt']]);return 1027

def main():
 clock('stage4_recount_before');calls=[json.loads(t)for t in(G/'RELATION_CALLS1017.jsonl').read_text().splitlines()];assert len(calls)==len({s['name']for s in calls});by={};nw=0;chars=0
 for s in calls:
  ip=G/'inputs'/(s['name']+'.in');op=G/'outputs'/(s['name']+'.jsonl');assert sha(ip)==s['input_sha256']and sha(op)==s['output_sha256'];d=packet(ip);raw=[json.loads(t)for t in op.read_text().splitlines()];hs=[h for h in raw if'q'in h];z=raw[-1];assert len(hs)==s['hits']==z['hits']and z['exhaustive']==s['exhaustive']and z['status']==s['status'];by[s['name']]=(s,d,hs)
  if d['N']==83:
   assert d['cap']==300 and d['rt']==28 and d['domains']==[list(range(d['A'])),list(range(d['A'])),[0],[0]]
   for h in hs:chars+=replay(h,d);nw+=1
 arms=[];regenerated=0
 for a in read(R/'GATE_RESULT1017.json')['arms']:
  A=a['A'];jobs=read(G/f'GATE_A{A}_jobs.json');rows=read(G/f'GATE_A{A}_rows.json');assert digest(rows)==a['rows_sha256'];seal=read(R/f'GATE_OUTPUT_SEAL_A{A}_1017.json');assert seal['sealed_before_answer_read']and seal['outputs']==[dict(name=s['name'],sha256=s['output_sha256'])for s in rows];negs=[];success=[]
  inp=read(R/f'GATE_INPUT_SEAL_A{A}_1017.json');assert inp['jobs']==[dict(name=j['name'],sha256=digest([j['ct'],j['known']]))for j in jobs]
  for i in range(4):
   ans=read(G/'answers'/f'GATE_A{A}_{i}.json');parent=next(j['ct']for j in jobs if j['tag']==f'p{i}');assert encrypt('M61_A4',ans['w'],ans['q'],ans['text'],A)==parent;chars+=1027;hs=[]
   assert sha(G/'answers'/f'GATE_A{A}_{i}.json')==inp['answers'][i]['sha256']
   for s in rows:
    ss,d,hh=by[s['name']];j=next(j for j in jobs if j['name']==s['name']);assert d['ct']==j['ct']and d['known']==j['known']
    if s['tag']==f'p{i}':hs+=hh
    if s['plant']==i and(s['tag']!=f'p{i}'or s['index']!=ans['hidden_index']):negs.append(s)
   hs.sort(key=lambda h:(h['w'],h['q']));correct=1027-sum(x!=y for b,c in zip(ans['text'],hs[0]['text'])for x,y in zip(b,c))if hs else 0;assert correct==a['grades'][i]['correct'];success.append(correct>=1007)
   if hs:
    cert=a['grades'][i]['certificate'];assert cert['correct']==correct and cert['all9_reencrypted']and cert['complete_legal_alternative_key']==dict(w=hs[0]['w'],q=hs[0]['q']);assert len(cert['residual'])==1027-correct
   kr=random.Random(ans['seed']);w=[kr.choice(d)for d in[list(range(A)),list(range(A)),[0],[0]]];q=list(range(83));kr.shuffle(q);assert w==ans['w']and q==ans['q']
   certs=read(R/f'GATE_NULL_CERTIFICATES_A{A}_1017.json')
   for k in range(2):
    nul,cert=null904(parent,1017400000+100*A+4*i+k,PAIRS);expected=next(z for z in certs if z['plant']==i and z['null']==k);assert all(cert[key]==v for key,v in expected.items()if key not in['plant','null']);assert nul==next(j['ct']for j in jobs if j['tag']==f'n{i}_{k}');regenerated+=1
  passing=len(rows)==252 and sum(success)>=3 and len(negs)==248 and all(s['status']=='EMPTY'and s['exhaustive']for s in negs);assert passing==a['passed'];arms.append(dict(A=A,passed=passing,plants=sum(success),correct=[g['correct']for g in a['grades']],calls=len(rows),negative_calls=len(negs),negative_empty=sum(s['status']=='EMPTY'and s['exhaustive']for s in negs),negative_keys=sum(s['hits']for s in negs),negative_caps=sum(not s['exhaustive']for s in negs),all_caps=sum(not s['exhaustive']for s in rows)))
 eyes=[];eye=read(R/'EYE_RESULT1017.json')
 for a in eye['arms']:
  A=a['A'];p=G/f'EYE_A{A}_rows.json'
  if not p.exists():assert a['eye_calls']==a['null_calls']==0;eyes.append(a);continue
  rows=read(p);nr=[s for s in rows if s['kind']=='null'];er=[s for s in rows if s['kind']=='eye'];assert len(nr)==a['null_calls']and len(er)==a['eye_calls']
  for kind,rr in [('null',nr),('eye',er)]:assert a[kind+'_keys']==sum(by[s['name']][0]['hits']for s in rr)and a[kind+'_caps']==sum(not by[s['name']][0]['exhaustive']for s in rr)
  ct=read(G/'EYE_INPUT1017.json')['ciphertext'];eff=read(G/f'EFFECTIVE_A{A}.json')
  if er:assert len(nr)==4*len(eff)and all(s['status']=='EMPTY'and s['exhaustive']for s in nr)and next(z for z in arms if z['A']==A)['passed']
  certs=read(R/f'EYE_NULL_CERTIFICATES_A{A}_1017.json')
  for i in range(4):
   nul,cert=null904(ct,1017900000+4*[27,30].index(A)+i);assert cert==certs[i];regenerated+=1
   for s in nr:
    if s['null']==i:assert by[s['name']][1]['ct']==nul and by[s['name']][1]['known']==eff[s['index']]['known']
  for s in er:assert by[s['name']][1]['ct']==ct and by[s['name']][1]['known']==eff[s['index']]['known']
  eyes.append(a)
 # Replay the unchanged historical truth and diagnostic witnesses independently.
 for name in['REPLAY1016','PROFILE78723']:
  d=packet(G/'inputs'/(name+'.in'));raw=[json.loads(t)for t in(G/'outputs'/(name+'.jsonl')).read_text().splitlines()]
  for h in raw:
   if'q'in h:chars+=replay(h,d);nw+=1
 write(R/'RECOUNT1017.json',dict(passed=True,gates=arms,eyes=eyes,native_calls=len(calls),all_fullsize_witnesses_reencrypted=nw,characters_reencrypted=chars,nulls_regenerated=regenerated,no_ungated_eye_calls=all(not n.startswith(f'EYE_A{a["A"]}_')for a in arms if not a['passed']for n in by)));clock('stage4_recount_done',calls=len(calls),witnesses=nw,characters=chars,nulls=regenerated)
if __name__=='__main__':main()
