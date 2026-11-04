"""Independent saved-packet recount; no production decoder/adapter imports."""
from m77_1032_common import *

def parse(path):
 tok=iter(Path(path).read_text().split());n,a,b=int(next(tok)),int(next(tok)),int(next(tok));cap=float(next(tok));limit,en,arm,seed,profile=[int(next(tok))for _ in range(5)]
 domains=[[int(next(tok))for _ in range(int(next(tok)))]for j in range(4)];q=[int(next(tok))for _ in range(n)];ct=[];cr=[]
 for _ in range(b):
  length,known=int(next(tok)),int(next(tok));ct.append([int(next(tok))for _ in range(length)]);cr.append([int(next(tok))for _ in range(known)])
 assert not list(tok);return dict(n=n,a=a,ct=ct,cr=cr,cap=cap,limit=limit,en=en,arm=arm,seed=seed,domains=domains,q=q)

@functools.lru_cache(None)
def geometry(model,n,a,x,k):
 """Third implementation: physical inverse rotations, then labelled-card moves."""
 reader=[2*((letter+k)%a)for letter in range(a)];engine_sites=[3*z for z in range(a)]if a<=27 else[n*z//a for z in range(a)]
 chart=[-1]*n
 for p,r in zip(engine_sites,reader):chart[p]=r
 remainder=[p for p in range(n)if p not in reader];it=iter(remainder)
 for i in range(n):
  if chart[i]<0:chart[i]=next(it)
 bank=list(range(0,2*a,2));other=sorted(set(range(n))-set(bank))
 if model=='RESERVEWEAVE':other=[other[i]for i in range(0,len(other),2)]+[other[i]for i in range(1,len(other),2)]
 moves=[]
 for letter in range(a):
  shift_letter=(letter+k)%a;previous=list(range(n))
  if shift_letter:
   for group,amount in [(bank,shift_letter+x),(other,3*shift_letter+x)]:
    for index,site in enumerate(group):previous[site]=group[(index-amount)%len(group)]
  moves.append(tuple(previous[(p-1)%n]if model=='PRETURN'else(previous[p]-1)%n for p in range(n)))
 return reader,chart,moves

def trace(model,p,w,q,mutant=None,tablebytes=None):
 n,a=p['n'],p['a'];rs,chart,moves=geometry(model,n,a,*w[:2])
 if mutant:
  rs=[3*z for z in range(a)]if a<=27 else[n*z//a for z in range(a)];chart=list(range(n));moves=[]
  for z in range(a):
   start=((w[0]*a+w[1])*a+z)*n;row=list(tablebytes[start:start+n]);assert sorted(row)==list(range(n));moves.append([row.index(i)for i in range(n)])
 assert sorted(q)==list(range(n));output=[]
 for ct,cr in zip(p['ct'],p['cr']):
  pos=[chart[v]for v in q];text=[]
  for glyph in ct:
   if pos[glyph]not in rs:return None
   letter=rs.index(pos[glyph]);text.append(letter);pos=[moves[letter][v]for v in pos]
  if text[:len(cr)]!=cr:return None
  # Re-encrypt from an independent reset and source letters.
  pos=[chart[v]for v in q];enc=[]
  for letter in text:enc.append(pos.index(rs[letter]));pos=[moves[letter][v]for v in pos]
  assert enc==ct;output.append(text)
 return output

def forced_root(model,p,x,k):
 rs,chart,moves=geometry(model,p['n'],p['a'],x,k);n=p['n'];q=[-1]*n;owner=[-1]*n;positions=[list(range(n))for _ in p['ct']];cursors=[0]*len(positions);changed=True
 while changed:
  changed=False
  for j in reversed(range(len(positions))):
   while cursors[j]<len(p['ct'][j]):
    t=cursors[j];g=p['ct'][j][t];pos=positions[j]
    if t<len(p['cr'][j]):
     letter=p['cr'][j][t];origin=pos.index(rs[letter])
     if(q[g]>=0 and q[g]!=origin)or(owner[origin]>=0 and owner[origin]!=g):return False
     q[g]=origin;owner[origin]=g
    elif q[g]>=0:
     site=pos[q[g]]
     if site not in rs:return False
     letter=rs.index(site)
    else:break
    positions[j]=[moves[letter][v]for v in pos];cursors[j]+=1;changed=True
 return True

def pattern(row):
 names={};return[names.setdefault(z,len(names))for z in row]
def lcp(a,b):return next((i for i,(x,y)in enumerate(zip(a,b))if x!=y),min(len(a),len(b)))
def fork(i,j):return 24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in[4,6,7,8]and j in[4,6,7,8]else 5

def main():
 clock('recount_before');calls=[json.loads(s)for s in(G/'CALLS1032.jsonl').read_text().splitlines()];assert len(calls)==len({r['name']for r in calls});keys=chars=0;by={};table_checks=[]
 # All6 full-size normal tables must equal independent physical geometry.
 for model in ['PRETURN','RESERVEWEAVE','BASE']:
  for a in [27,30]:
   path=G/f'{model}_N83_A{a}_normal.actions';data=path.read_bytes();offset=0
   for x,k in itertools.product(range(a),repeat=2):
    rs,chart,moves=geometry(model,83,a,x,k);hi=[chart.index(v)for v in range(83)]
    for move in moves:
     back=[move.index(v)for v in range(83)];want=bytes(hi[back[chart[p]]]for p in range(83));assert data[offset:offset+83]==want;offset+=83
   assert offset==len(data);table_checks.append(dict(model=model,A=a,bytes=offset,sha256=sha(path)))
 for r in calls:
  for field in ['input','output','table']:assert sha(r[field]['path'])==r[field]['sha256']
  p=parse(r['input']['path']);rows=[json.loads(s)for s in Path(r['output']['path']).read_text().splitlines()];hs=[s for s in rows if s['type']=='witness'];assert len(hs)==r['keys']==rows[-1]['keys'];assert rows[-1]['status']==r['status'];by[r['name']]=(r,p,hs)
  for h in hs:
   assert all(v in d for v,d in zip(h['keyword'],p['domains']));text=trace(r['model'],p,h['keyword'],h['q'],r.get('mutant'),Path(r['table']['path']).read_bytes()if r.get('mutant')else None);assert text is not None;keys+=1;chars+=sum(map(len,text))
 # Full tiny domains again, independently using the third physical replay.
 small=[]
 for r in calls:
  if not r['name'].startswith(('control_','fault_')):continue
  _,p,hs=by[r['name']];got={(h['keyword'][0],h['keyword'][1],*h['q'])for h in hs};expected=set();data=Path(r['table']['path']).read_bytes()
  for x,k in itertools.product(range(p['a']),repeat=2):
   for q in itertools.permutations(range(p['n'])):
    text=trace(r['model'],p,[x,k,0,0],q,r.get('mutant'),data)
    if text is not None:expected.add((x,k,*q))
  assert expected==got;small.append(dict(name=r['name'],keys=len(got)))
 freeze=read(R/'PILOT_FREEZE1032.json');assert all(sha(ROOT/'scripts'/s)==v for s,v in freeze['implementation'].items())
 pilot=read(R/'PILOT1032.json');seal=read(R/'PILOT_INPUT_SEAL1032.json');pilot_checks=[];null_checks=[];roots=[]
 for job in seal['jobs']:
  assert sha(job['path'])==job['sha256']and sha(job['answer'])==job['answer_sha256'];p=read(job['path']);ans=read(job['answer']);model=job['model'];a=job['A']
  record=next(r for r in pilot['records']if r['name']==job['name']);actual=[]
  for stage in record['stages']:
   assert stage['name']in by;actual+=by[stage['name']][2]
  assert actual==record['witnesses']
  if job['kind']=='plant':
   if actual:
    h=actual[0];pt=trace(model,p,h['keyword'],h['q']);assert pt is not None
    original=trace(model,dict(p,cr=ans['text']),ans['w'],ans['q']);assert original==ans['text'];correct=sum(x==y for b,c in zip(pt,original)for x,y in zip(b,c));assert record['grade']['correct']==correct and record['grade']['owner_pass']==(100*correct>=98*1027)
   else:assert not record['grade']['owner_pass']
   assert record['required_owner_pass']==(ans['required_structure']and record['grade']['owner_pass'])
   original=ans['original_text'];corpus=(G/f'books/A{a}_{ans["source"]["book"]}.txt').read_text();alphabet=ALPH[a]
   for w in ans['source']['windows']:assert ''.join(alphabet[v]for v in original[w['body']][w['start']:w['start']+w['length']])==corpus[w['offset']:w['offset']+w['length']]
   pilot_checks.append(dict(model=model,case=job['case'],required=ans['required_structure'],correct=record['grade']['correct'],owner_pass=record['required_owner_pass']))
  else:
   parent=read(next(j['path']for j in seal['jobs']if j['model']==model and j['case']==job['case']and j['kind']=='plant'))['ct'];child=p['ct'];cert=read(G/f'inputs/pilot_{model}_{job["case"]}_null_certificate.json');flat=sum(parent,[]);cf=sum(child,[])
   checks=dict(lengths=list(map(len,child))==L,labels=set(cf)==set(range(83)),histograms=all(collections.Counter(x)==collections.Counter(y)for x,y in zip(parent,child)),no_doubles=all(x!=y for row in child for x,y in zip(row,row[1:])),forks=all(lcp(child[i],child[j])==fork(i,j)for i,j in itertools.combinations(range(9),2)),mask=[parent[0][i]==parent[1][i]for i in range(98)]==[child[0][i]==child[1][i]for i in range(98)],declared18=all(pattern(child[i][s:s+n])==pattern(child[j][t:t+n])for i,s,j,t,n in cert['extra_pairs']),fixed=all(not z or x==y for z,x,y in zip(cert['fixed'],flat,cf)),protected=all(not z or cert['permutation'][x]==y for z,x,y in zip(cert['mask'],flat,cf)),change=sum(x!=y for x,y in zip(flat,cf))>=30)
   assert all(checks.values())and all(cert['checks'].values());null_checks.append(dict(model=model,case=job['case'],checks=checks))
  # Exact root compatibility is a separate, no-language diagnostic.
  right=sum(forced_root(model,p,x,k)for x,k in itertools.product(range(a),repeat=2));wrong=sum(forced_root('BASE',p,x,k)for x,k in itertools.product(range(a),repeat=2));roots.append(dict(model=model,case=job['case'],kind=job['kind'],candidate_roots=right,A4_roots=wrong))
 for file in ['PILOT_OUTPUT_SEAL1032.json','BASELINE_OUTPUT_SEAL1032.json']:
  for p in read(R/file)['outputs']:assert sha(p['path'])==p['sha256']
 sourcecalls=[json.loads(s)for s in(G/'SOURCE_CALLS1032.jsonl').read_text().splitlines()];assert len(sourcecalls)==len({r['name']for r in sourcecalls})
 for r in sourcecalls:
  assert sha(r['input']['path'])==r['input']['sha256']and sha(r['output']['path'])==r['output']['sha256'];z=read(r['output']['path']);assert z['status']==r['status']and z['expansions']==r['expansions']
  if z['status']=='BEAM_EMPTY':assert z['counts'][-1]==0 and z['completed']==24+len(z['counts'])
 assert all(s['required_owner_passes']==sum(p['owner_pass']for p in pilot_checks if p['model']==s['model'])for s in pilot['summaries'])
 write(R/'RECOUNT1032.json',dict(status='PASS',native_decode_calls=len(calls),source_construction_calls=len(sourcecalls),primary_numerical_executable_calls=len(calls)+len(sourcecalls),null_constructions=dict(preflight=8,pilot=8),witnesses=keys,reencrypted_characters=chars,reduced_complete_set_recounts=len(small),tiny=small,full_table_checks=table_checks,pilot_checks=pilot_checks,null_checks=null_checks,root_diagnostics=roots,native_decode_seconds=sum(r['seconds']for r in calls),source_seconds=sum(r['seconds']for r in sourcecalls),output_seals=True,no_Eye_replay=True,scope='Independent third physical coordinate implementation and full tiny enumerations. Heuristic source searches are recounted from authenticated input/output/call records, not falsely called exhaustive. No Eye payload read/hash/search.'))
 if (R/'REGENERATION1032.json').exists():
  z=read(R/'RECOUNT1032.json');z['regeneration']=read(R/'REGENERATION1032.json');z['numerical_executable_calls_including_same_seed_replay']=len(calls)+len(sourcecalls)+z['regeneration']['source_calls'];z['null_constructions']['same_seed_regeneration']=z['regeneration']['null_replays'];write(R/'RECOUNT1032.json',z)
 clock('recount_complete',calls=len(calls),source_calls=len(sourcecalls),witnesses=keys,characters=chars)
if __name__=='__main__':main()
