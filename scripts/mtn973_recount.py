"""Independent census/grade arithmetic and inverse-position physical replay."""
from mtn973_common import *
from mtn973_reference import maps,decode
from mtn973_ties import T
from mtn973_independent import independent_blocks
OLD=ROOT/'results/free_naming_crib_972_20261103';OG=OLD/'generated'
def physical(pt,w,q,rule,A,N=83):
 actions=maps(rule,A,w,N);inverse=[]
 for action in actions:
  inv=[0]*N
  for x,y in enumerate(action):inv[y]=x
  inverse.append(inv)
 out=[]
 for text in pt:
  pos=q[:];body=[];hist=[]
  for t,a in enumerate(text):
   site=N*((a+sum(hist))%A)//A;body.append(pos.index(site));pos=[(p-1)%N for p in pos]if t<3 else[inverse[text[t-3]][p]for p in pos];hist=(hist+[a+1])[-3:]
  out.append(body)
 return out

def census(z):
 assert z['stats']['leaves']==len(z['hits'])
 status='UNKNOWN'if z['stats']['capped']else'WITNESS_LIMIT'if z['stats']['solution_limit']else'LEGAL'if z['hits']else'EMPTY'
 assert status==z['status'];assert z['exhaustive']==(not(z['stats']['capped']or z['stats']['solution_limit']))

def run():
 clock('stage5_recount_before');started=time.monotonic();total=collections.Counter();m=read(R/'TIE_FREEZE.json')['m'];det=[]
 # Fresh retention plants: no search was run on these packets.
 retention=read(R/'RETENTION.json')['rows']
 for i,row in enumerate(retention):
  d=read(G/f'controls/retention{i}.json');ct=d['ciphertext'];pt=d['source']['plaintext'];assert physical(pt,d['word'],d['q'],row['rule'],row['A'])==ct;assert independent_blocks(ct)==d['hits'];flat=flatten(pt)
  for v in row['margins']:
   t=T(ct,v['m']);assert v['true']==sum(flat[a]==flat[b]for a,b in t['pairs']);assert v['pairs']==len(t['pairs'])
  total['retention_packets']+=1
 # Reduced oracle outputs, independently regenerate expected legal sets.
 for row in read(R/'CONTROLS.json')['rows']:
  d=read(G/f"controls/{row['rule']}_{row['A']}_{row['kind']}_{row['covered']}.json");z=d['result'];census(z);N=row['N'];A=row['A'];ct=d['ciphertext'];expected=set()
  # Allowed domains are three permutable sites and all other labels fixed.
  choices=[i for i,a in enumerate(d['allowed'])if sum(a)>1];fixed=[next(p for p,v in enumerate(a)if v)for a in d['allowed']];sites=[p for p,v in enumerate(d['allowed'][choices[0]])if v]if choices else[]
  for w in itertools.product(range(2),repeat=6):
   for perm in itertools.permutations(sites):
    q=fixed[:]
    for c,p in zip(choices,perm):q[c]=p
    pt=decode(ct,w,q,row['rule'],A,N)
    if pt is None:continue
    flat=flatten(pt)
    if all(x[:len(pr)]==pr for x,pr in zip(pt,d['crib']))and all(flat[a]==flat[b]for a,b in d['ties']):expected.add((w,tuple(q),tuple(map(tuple,pt))))
  got={(tuple(h['word']),tuple(h['q']),tuple(map(tuple,h['plaintext'])))for h in z['hits']};assert got==expected
  for h in z['hits']:assert physical(h['plaintext'],h['word'],h['q'],row['rule'],A,N)==ct;total['reduced_witnesses']+=1
  total['reduced_censuses']+=1
 # Saved untied production replays.
 for row in read(R/'REPLAY.json')['calls']:
  ident=row['plant'];z=read(G/f"controls/replay_{ident}_{row['rung']}.json");old=read(OG/f"outputs/{ident}_{row['rung']}.json");ct=read(OG/f'inputs/{ident}.json')['ciphertext'];rule,alpha,_=ident.split('_');A=int(alpha[1:]);census(z);assert z['status']==old['status']and z['hits']==old['hits']
  for h in z['hits']:assert physical(h['plaintext'],h['word'],h['q'],rule,A)==ct;total['untied_replay_witnesses']+=1
  total['untied_replay_censuses']+=1
 # Every owned production output must have an entry in the append-only census.
 entries=[json.loads(s)for s in(R/'CALLS.jsonl').read_text().splitlines()];paths=[]
 for row in entries:
  p=ROOT/row['output'];inp=ROOT/row['input'];assert sha(p)==row['output_sha256']and sha(inp)==row['input_sha256'];z=read(p);i=read(inp);census(z);assert z['stats']==row['stats']and z['status']==row['status'];ans=read(OG/f"answers/{i['plant']}.json")['source']['plaintext'];acc=[]
  for h in z['hits']:
   assert sorted(h['q'])==list(range(83))and all(0<=a<i['A']for a in h['word']);assert physical(h['plaintext'],h['word'],h['q'],i['rule'],i['A'])==i['ciphertext'];flat=flatten(h['plaintext']);assert all(flat[a]==flat[b]for a,b in i['ties']);assert all(x[:len(pr)]==pr for x,pr in zip(h['plaintext'],i['crib']));acc.append(sum(x==y for x,y in zip(flat,flatten(ans))));total['physical_witnesses']+=1;total['physical_characters']+=len(flat)
  assert acc==row['grade']['correct'];total['search_censuses']+=1;total['dfs_nodes']+=z['stats']['nodes'];total['status_'+z['status']]+=1;total['kind_'+i['kind']]+=1;paths.append(p.name)
 assert len(paths)==len(set(paths));assert set(paths)=={p.name for p in(G/'outputs').glob('*.json')}
 for rule in RULES:
  for A in[27,30]:
   d=read(R/f'PILOT_{rule}_A{A}.json');assert len(d['plants'])==2
   for p in d['plants']:
    ident=p['ident'];ct=read(OG/f'inputs/{ident}.json')['ciphertext'];a=read(OG/f'answers/{ident}.json');s=a['source'];assert physical(s['plaintext'],a['word'],a['q'],rule,A)==ct;src=(OG/f"books/A{A}_{s['book']}.txt").read_text();replay=[[None]*n for n in L]
    for w in s['windows']:
     text=src[w['offset']:w['offset']+w['length']]
     for j,c in enumerate(text):assert replay[w['body']][w['start']+j]in(None,c);replay[w['body']][w['start']+j]=c
    assert [''.join(x)for x in replay]==s['text'];total['source_characters']+=1027
    for tag,cipher in [('parent',ct)]+[(f'null{ni}',read(OG/f'inputs/{ident}_null{ni}.json')['ciphertext'])for ni in range(2)]:
     t=T(cipher);assert t['passages']==independent_blocks(cipher),'FAILED_CONTROL_DETECTOR_RECOUNT';saved=read(G/f"inputs/{ident}{''if tag=='parent'else'_'+tag}_T.json");assert t==saved;total['independent_detectors']+=1
     if tag!='parent':
      for b in range(9):assert collections.Counter(cipher[b])==collections.Counter(ct[b])and cipher[b][:OPEN[b]+1]==ct[b][:OPEN[b]+1]
      assert all(x!=y for row in cipher for x,y in zip(row,row[1:]));total['structural_packets']+=1
     det.append(dict(plant=ident,kind=tag,passages=len(t['passages']),pairs=t['pair_count'],positions=t['positions']))
   clock('stage5_recount_cell_checkpoint',rule=rule,A=A,censuses=total['search_censuses'])
 pins=read(R/'PINS.json');assert all(sha(ROOT/p)==v['sha256']for p,v in pins.items()),'HISTORICAL_PIN_CHANGED';f=read(R/'PILOT_FREEZE.json');assert all(sha(ROOT/p)==h for p,h in f['solver_files'].items()),'FROZEN_SOLVER_CHANGED';assert sha(OG/'MENU.json')==f['menu_sha256']
 write(R/'DETECTOR_RECOUNT.json',dict(rows=det));write(R/'RECOUNT.json',dict(label='PASS',totals=dict(total),historical_pins_unchanged=True,frozen_solver_unchanged=True,scope='Independent full reduced-set enumeration, every saved census and ordered replay, all source windows, independent959 detector on all72 pilot/null packets, all output seals, tie/crib predicates and inverse-location physical reencryption. No Eye access or recovery rerun.'))
 charge('stage5_independent_recount',time.monotonic()-started);clock('stage5_recount_checkpoint',**dict(total))
if __name__=='__main__':run()
