"""Supplementary audit of closed step246 output; does not alter the sealed census."""
import json,hashlib,math,random,sys,datetime,time
from pathlib import Path
from collections import deque
from census import factorize
from validators import scatter,validate_component
from primitives import factor_queries
from sealcheck import check
P=Path(__file__).resolve().parent
H=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/training_vs_functional_key_freedom_20261029')
def digest(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def sha(path):
 b=path.read_bytes();return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def closure(readers,actions):
 seen=set(readers);q=deque(seen)
 while q:
  x=q.popleft()
  for u in actions:
   y=u[x]
   if y not in seen:seen.add(y);q.append(y)
 return seen

def select_nonmenu(n,deck,unused,options,base,menu,count,seed):
 # A keyed finite reservoir: independent uniform Cartesian draws, with
 # deterministic rejection of menu members and prior accepted members.
 available=count-len(menu);need=min(16,available);rng=random.Random(seed);out=[];seen=set(menu);tries=0
 while len(out)<need and tries<100000:
  tries+=1;d=list(deck);vals=[d[x] for x in unused];rng.shuffle(vals)
  for x,v in zip(unused,vals):d[x]=v
  indexes=tuple(rng.randrange(len(c)) for c in options); key=(tuple(d),indexes)
  if key not in seen:seen.add(key);out.append(key)
 assert len(out)==need
 return out,available,tries

def menu_keys(row,D,U,opts):
 unused=set(range(len(D)))-set(row['initial_query_sites']);base=[opts[a].index(U[a]) for a in range(len(U))];out=[]
 for desc in row['menu']:
  d=list(D);idx=base.copy()
  if desc['kind']=='initial_deck':
   x,y=desc['sites'];assert x in unused and y in unused;d[x],d[y]=d[y],d[x]
  elif desc['kind']=='layer':
   a=desc['letter'];i=desc['rank'];pool=[j for j,u in enumerate(opts[a]) if u!=U[a]];idx[a]=pool[i]
   assert row['letters'][a]['actions'][idx[a]]['transcript'][desc['layer']]==desc['pair']
  else:assert desc['kind']=='base'
  out.append((tuple(d),tuple(idx)))
 assert len(set(out))==len(out)
 return set(out)

def main():
 check();seal=json.loads((P/'FOLLOWUP_SEAL.json').read_text())
 for name,pin in seal['pins'].items():assert sha(Path(name) if name.startswith('/') else P/name)==pin,name
 closed=json.loads((P/'CLOSED_OUTPUT.json').read_text());assert sha(P/closed['path'])=={'bytes':closed['bytes'],'sha256':closed['sha256']}
 data=json.loads((P/'generated/packets.json').read_text())['rows'];rows=json.loads((P/'generated/CENSUS.json').read_text());assert len(data)==len(rows)==16
 counts={r['id']:r for r in json.loads((H/'CLASS_COUNTS.json').read_text())['cases']};censuses={r['id']:r for r in json.loads((H/'CENSUS.json').read_text())['cases']}
 comparisons=0;digests=0;replays=0;characters=0;output=[]
 for i,(item,row) in enumerate(zip(data,rows)):
  assert time.time()-1793298750 < 10800-1200, "delivery reserve reached"
  assert item['packet']['id']==row['id'];p=item['packet'];k=item['key'];D=tuple(k['D']);r=tuple(k['r']);U=list(map(tuple,k['U']));n=p['N'];S=tuple(k['S']);fs=factorize(k,p['m']);opts=[[tuple(e['action']) for e in q['actions']] for q in row['letters']]
  I=set(row['initial_query_sites']);unused=sorted(set(range(n))-I);menu=menu_keys(row,D,U,opts);assert math.factorial(len(unused))*math.prod(map(len,opts))==int(row['count'])
  full=closure(r,U); old=counts.get(row['id']); oldc=censuses.get(row['id']); oldfields=0; olddigests=0;probe_replays=0
  if old:
   c=old['counts'];assert sorted(full)==c['base_allword_reachable_sites'];assert sorted(set(range(n))-full)==c['invisible_deck_sites'];comparisons+=2;oldfields+=2
   for a,(new,hist) in enumerate(zip(row['letters'],c['letters'])):
    assert hist['index']==a and hist['letter']==p['alphabet'][a];comparisons+=2;oldfields+=2
    layer=factor_queries(S,fs[a],set(new['action_query_sites']));assert [sorted(x) for x in layer]==new['layer_query_sites']
    fields={'action_query_sites':new['action_query_sites'],'layer_query_sizes':list(map(len,layer)),'free_layers':new['free_layers'],'selected_layer':new['selected_layer'],'selected_layer_unqueried_sites':new['selected_layer_unqueried_sites'],'distinct_actions':len(opts[a]),'equal_on_reachable_actions':sum(all(u[x]==U[a][x] for x in full) for u in opts[a])}
    for key,value in fields.items():assert hist[key]==value,(row['id'],a,key);comparisons+=1;oldfields+=1
    j=new['selected_layer'];entries=[{'pair':None if j is None else e['transcript'][j],'action':e['action']} for e in new['actions']]
    assert hist['layer_query_sha256']==digest([sorted(x) for x in layer]);assert hist['action_list_sha256']==digest(entries);digests+=2;olddigests+=2
   assert len(c['letters'])==len(row['letters']);assert oldc['menu_keys']==len(row['menu']);comparisons+=2;oldfields+=2
   signatures=[]
    # Historical response table order follows the emitted menu descriptors.
   for desc in row['menu']:
    one=dict(row);one['menu']=[desc];onekey=next(iter(menu_keys(one,D,U,opts)));d,idx=onekey; actions=[opts[a][j] for a,j in enumerate(idx)]
    signatures.append(tuple(scatter(d,actions,r,w) for w in oldc['probes']))
    probe_replays+=len(oldc['probes'])
   assert digest(signatures)==oldc['response_table_sha256'] and len(set(signatures))==oldc['distinct_signatures'];digests+=1;olddigests+=1;comparisons+=1;oldfields+=1
  samples,available,tries=select_nonmenu(n,D,unused,opts,U,menu,int(row['count']),246000000+i)
  for d,idx in samples:
   actions=[opts[a][j] for a,j in enumerate(idx)]
   for a,j in enumerate(idx): assert validate_component(S,row['letters'][a]['actions'][j]['transcript'],actions[a],r,r[a])
   for body in p['known']: assert scatter(d,actions,r,body['pt'])==tuple(body['ct']);replays+=1;characters+=len(body['pt'])
  output.append({'id':row['id'],'class_size':row['count'],'menu':len(menu),'available_nonmenu':str(available),'requested':16,'found':len(samples),'draws':tries,'nonmenu_distinct':len(set(samples)),'samples':[{'deck':d,'action_indices':idx} for d,idx in samples],'step179_explicit_checks':oldfields,'step179_digest_checks':olddigests,'step179_probe_replays':probe_replays,'base_reachable_sites':len(full)})
  print(json.dumps({'checkpoint':row['id'],'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'samples':len(samples)}),flush=True)
 result={'cases':output,'explicit_checks':comparisons,'digest_checks':digests,'training_bodies':replays,'training_characters':characters,'probe_replays':sum(x['step179_probe_replays'] for x in output),'status':'INCOMPLETE_NONMENU_CLASS_EXHAUSTED' if any(x['found']<16 for x in output) else 'PASS','diagnostic_semantics':'Count legal complete replacement actions agreeing with the base action on the base all-action reader-reachable set, as described in the step179 written class statement.'}
 (P/'generated/FOLLOWUP.json').write_text(json.dumps(result,separators=(',',':'))+'\n')
 print(json.dumps({'summary':{k:v for k,v in result.items() if k!='cases'}}),flush=True)
if __name__=='__main__':main()
