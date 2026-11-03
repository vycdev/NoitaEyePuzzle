"""Saved-census recount and independent physical position replay; no solver calls."""
from fnc972_common import *
from fnc972_reference import maps

def physical(pt,w,q,rule,A):
 # Different direction/state from the forward-deck verifier used in production.
 pulls=maps(rule,A,w);inverse=[]
 for pull in pulls:
  inv=[0]*83
  for x,y in enumerate(pull):inv[y]=x
  inverse.append(inv)
 out=[]
 for row in pt:
  position=q[:];result=[];hist=[]
  for t,a in enumerate(row):
   site=83*((a+sum(hist))%A)//A;result.append(position.index(site))
   position=[(x-1)%83 for x in position]if t<3 else[inverse[row[t-3]][x]for x in position]
   hist=(hist+[a+1])[-3:]
  out.append(result)
 return out

def main():
 clock('stage5_recount_before');t=time.monotonic();tot=collections.Counter();checked=[];sources=read(R/'PILOT_FREEZE.json')['books'];index={(x['alphabet'],x['book']):x for x in sources}
 def check(z,path,ct,answer,rule,A,saved):
  assert sha(path)==saved['output_sha256'];assert z['stats']==saved['stats'];assert z['status']==saved['status'];assert z['exhaustive']==saved['exhaustive'];assert len(z['hits'])==z['stats']['leaves'];assert len(z['hits'])==saved['grade']['witnesses']
  # Independent status logic and independent count/accuracy computation.
  status='UNKNOWN'if z['stats']['capped']else'WITNESS_LIMIT'if z['stats']['solution_limit']else'LEGAL'if z['hits']else'EMPTY';assert status==z['status'];acc=[]
  for h in z['hits']:
   assert sorted(h['q'])==list(range(83));assert physical(h['plaintext'],h['word'],h['q'],rule,A)==ct;acc.append(sum(x==y for u,v in zip(h['plaintext'],answer)for x,y in zip(u,v)));tot['physical_witnesses']+=1;tot['physical_characters']+=1027
  assert acc==saved['grade']['correct'];tot['search_censuses']+=1;tot['statuses_'+status]+=1;tot['dfs_nodes']+=z['stats']['nodes'];tot['witnesses']+=len(acc)
 for rule in RULES:
  for A in [27,30]:
   data=read(R/f'PILOT_{rule}_A{A}.json');assert len(data['plants'])==2
   for pi,plant in enumerate(data['plants']):
    ident=f'{rule}_A{A}_{pi}';a=read(G/f'answers/{ident}.json');s=a['source'];pt=s['plaintext'];ct=read(G/f'inputs/{ident}.json')['ciphertext'];assert physical(pt,a['word'],a['q'],rule,A)==ct;validate_framing(pt);validate_framing(ct)
    source=(G/f'books/A{A}_{plant["source_book"]}.txt').read_text();assert sha(G/f'books/A{A}_{plant["source_book"]}.txt')==index['A'+str(A),plant['source_book']]['sha256'];replay=[[None]*n for n in L]
    for win in s['windows']:
     part=source[win['offset']:win['offset']+win['length']];b=win['body'];start=win['start']
     for j,c in enumerate(part):assert replay[b][start+j]in(None,c);replay[b][start+j]=c
    assert [''.join(r)for r in replay]==s['text'];tot['source_characters']+=1027
    for b,u,c,v,n in s['history']:assert pt[b][u:u+n]==pt[c][v:v+n];tot['history40']+=1
    for b,u,c,v,n in s['contexts']:assert pattern(ct[b][u:u+n])==pattern(ct[c][v:v+n]);tot['contexts37']+=1
    for z in plant['rungs']:
     p=G/f'outputs/{ident}_{z["rung"]}.json';check(read(p),p,ct,pt,rule,A,z);tot['true_rungs']+=1
    for di,z in enumerate(plant['wrong']):
     p=G/f'outputs/{ident}_decoy{di}.json';check(read(p),p,ct,pt,rule,A,z);tot['wrong_cribs']+=1
    for ni,z in enumerate(plant['nulls']):
     nc=read(G/f'inputs/{ident}_null{ni}.json');cipher=nc['ciphertext'];certificate=nc['certificate'];assert certificate['parent_sha256']==digest(ct)and certificate['null_sha256']==digest(cipher);validate_framing(cipher)
     for b in range(9):assert collections.Counter(cipher[b])==collections.Counter(ct[b]);assert cipher[b][:OPEN[b]+1]==ct[b][:OPEN[b]+1];assert all(x!=y for x,y in zip(cipher[b],cipher[b][1:]))
     for b,u,c,v,n in s['pairs']:assert pattern(cipher[b][u:u+n])==pattern(cipher[c][v:v+n]);tot['null_copies34']+=1
     p=G/f'outputs/{ident}_null{ni}.json';check(read(p),p,cipher,pt,rule,A,z);tot['structural_nulls']+=1
    checked.append(dict(rule=rule,A=A,plant=pi,input_sha256=sha(G/f'inputs/{ident}.json'),answer_sha256=sha(G/f'answers/{ident}.json')))
   clock('stage5_recount_cell_checkpoint',rule=rule,A=A,censuses=tot['search_censuses'])
 if(R/'LADDER_CONTROLS.json').exists():
  for row in read(R/'LADDER_CONTROLS.json')['rows']:
   rule=row['rule'];A=row['A'];name=row['rung']
   for z in row['calls']:
    pi=z['plant'];i=z['index'];ident=f'{rule}_A{A}_{pi}';ct=read(G/f'inputs/{ident}.json')['ciphertext']if z['kind']=='WRONG_CRIB'else read(G/f'inputs/{ident}_null{i}.json')['ciphertext'];pt=read(G/f'answers/{ident}.json')['source']['plaintext'];suffix=f'longwrong{i}'if z['kind']=='WRONG_CRIB'else f'longnull{i}';p=G/f'outputs/{ident}_{name}_{suffix}.json';check(read(p),p,ct,pt,rule,A,z);tot['longer_controls']+=1
   assert row['certified']==all(z['status']=='EMPTY'and z['exhaustive']for z in row['calls'])
 pins=read(R/'PINS.json')['files'];assert all(sha(ROOT/rel)==v['sha256']for rel,v in pins.items());f=read(R/'PILOT_FREEZE.json');assert all(sha(ROOT/rel)==h for rel,h in f['solver_files'].items());assert sha(G/'MENU.json')==f['menu_sha256'];assert read(R/'CONTROLS.json')['label']=='ENGINE_SOUND'
 # Owner gates/Eye are separately recounted if present; absence is not a pass.
 gates=read(R/'GATES.json')if(R/'GATES.json').exists()else{'run':0,'passes':0,'fails':0};eyes=read(R/'EYE_RESULTS.json')if(R/'EYE_RESULTS.json').exists()else{'run':0,'candidates':0}
 assert gates.get('run',0)==0 and eyes.get('run',0)==0,'Unexpected actual/gate outputs need explicit independent census'
 write(R/'RECOUNT.json',dict(label='PASS',totals=dict(tot),plants=checked,frozen_sources_unchanged=True,historical_pins_unchanged=True,gates=gates,eyes=eyes,scope='Independent saved census/status/seal/accuracy arithmetic, source-window reconstruction, shifted-copy and structural-null certificates, inverse-location physical reencryption of every saved witness. No recovery call or Eye rerun.'))
 charge('stage5_independent_recount',time.monotonic()-t);clock('stage5_recount_checkpoint',**dict(tot))
if __name__=='__main__':main()
