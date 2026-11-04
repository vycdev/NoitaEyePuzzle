"""Authenticate all saved calls, independently recount roots and null invariants."""
from cr1033_common import *
from cr1033_physical import physical
def parse_many(path):
 tokens=iter(Path(path).read_text().split());packets=[]
 while True:
  first=next(tokens,None)
  if first is None:break
  n=int(first);a=int(next(tokens));b=int(next(tokens));cap=float(next(tokens));limit,en,arm,seed,profile=[int(next(tokens))for _ in range(5)]
  domains=[[int(next(tokens))for _ in range(int(next(tokens)))]for _ in range(4)];q=[int(next(tokens))for _ in range(n)];ct=[];cr=[]
  for _ in range(b):
   length,known=int(next(tokens)),int(next(tokens));ct.append([int(next(tokens))for _ in range(length)]);cr.append([int(next(tokens))for _ in range(known)])
  packets.append(dict(n=n,a=a,ct=ct,cr=cr,cap=cap,limit=limit,en=en,arm=arm,seed=seed,domains=domains,q=q))
 return packets
def pattern(row):
 names={};return[names.setdefault(v,len(names))for v in row]
def lcp(a,b):return next((i for i,(x,y)in enumerate(zip(a,b))if x!=y),min(len(a),len(b)))
def replay_or_call(name,model,packets,independent=False):
 previous=[json.loads(s)for s in(G/'CALLS1033.jsonl').read_text().splitlines()]
 match=next((c for c in previous if c['name']==name),None)
 if match is None:return batch(name,model,packets,independent=independent)
 expected=''.join(encode(p)for p in packets);assert Path(match['input']['path']).read_text()==expected
 for field in['input','output','table']:assert sha(match[field]['path'])==match[field]['sha256']
 return[json.loads(s)for s in Path(match['output']['path']).read_text().splitlines()],match
def main():
 clock('recount_before');census=read(R/'CENSUS1033.json');controls=read(R/'CONTROLS1033.json')
 # Two independent consumers verify the complete supplied-key physical controls.
 witnesses=[];chars=0
 for model in controls['passing_rules']:
  packets=[]
  for i in range(4):
   ans=read(G/f'answers/truth_{model}_{i}.json');text,enc=physical(model,83,27,ans['w'],ans['q'],ct=ans['ct']);assert text==ans['text']and enc==ans['ct'];chars+=sum(map(len,text))
   packets.append(packet(ans['ct'],ans['text'],q=ans['q'],word=ans['w']))
  out,rec=replay_or_call('recount_witness_'+model,model,packets);ind,irec=replay_or_call('recount_witness_ind_'+model,model,packets,independent=True)
  assert all(x['survivor_ids']==y['survivor_ids']==[27*read(G/f'answers/truth_{model}_{i}.json')['w'][0]+read(G/f'answers/truth_{model}_{i}.json')['w'][1]]and x['root_complete']==1 for i,(x,y)in enumerate(zip(out,ind)))
  witnesses.append(dict(model=model,keys=4,characters=4108,census=rec,independent=irec))
 calls=[json.loads(s)for s in(G/'CALLS1033.jsonl').read_text().splitlines()];assert len(calls)==len({c['name']for c in calls});packet_count=0;keywords=0;seconds=0
 for c in calls:
  for field in['input','output','table']:assert sha(c[field]['path'])==c[field]['sha256']
  ps=parse_many(c['input']['path']);out=[]
  for s in Path(c['output']['path']).read_text().splitlines():
   try:out.append(json.loads(s))
   except ValueError:assert c.get('timed_out',False)
  assert len(ps)==c['packets']and len(out)==c.get('returned_packets',c['packets']);packet_count+=len(out)
  for p,o in zip(ps,out):
   expected=math.prod(map(len,p['domains']));assert len(o['survivor_ids'])==len(set(o['survivor_ids']))
   assert all((v//p['a'])in p['domains'][0]and(v%p['a'])in p['domains'][1]for v in o['survivor_ids'])
   if o['status']=='ROOT_CENSUS':assert o['words']==expected
   keywords+=o['words'];seconds+=o['seconds']
 # Independently recount the compact menu outcomes and the frozen exact test.
 from scipy.stats import binomtest
 outcomes=[];all_pairs=[]
 for s in census['rules']:
  assert sha(s['records']['path'])==s['records']['sha256'];rows=[json.loads(v)for v in Path(s['records']['path']).read_text().splitlines()];assert len(rows)==3068
  by={kind:sorted([r for r in rows if r['kind']==kind],key=lambda r:r['entry'])for kind in['eye','null']}
  assert all([r['entry']for r in by[k]]==list(range(1534))for k in by)
  for r in rows:
   if r['status']=='COMPLETE':assert r['words']==729 and r['surviving_keyword_count']==len(r['surviving_keyword_ids'])
   for root in r['surviving_keyword_ids']:all_pairs.append(dict(model=s['model'],kind=r['kind'],entry=r['entry'],keyword=[root//27,root%27,0,0]))
  E=sum(bool(e['surviving_keyword_count'])and not n['surviving_keyword_count']for e,n in zip(by['eye'],by['null']));N=sum(bool(n['surviving_keyword_count'])and not e['surviving_keyword_count']for e,n in zip(by['eye'],by['null']))
  p=float(binomtest(E,E+N,0.5,alternative='greater').pvalue)if E+N else 1.0
  assert E==s['eye_only']and N==s['null_only']
  if s['status']=='COMPLETE':assert p==s['one_sided_exact_p']and s['SIGNAL']==(p<.01)
  for kind in['eye','null']:
   assert sum(bool(r['surviving_keyword_count'])for r in by[kind])==s[kind+'_surviving_entries']
   assert sum(r['surviving_keyword_count']or 0 for r in by[kind])==s[kind+'_surviving_roots']
  outcomes.append(dict(model=s['model'],entries=3068,Eye_alive=s['eye_surviving_entries'],null_alive=s['null_surviving_entries'],p=p,compact_recount=True))
 write(R/'SURVIVING_PAIRS1033.json',dict(pairs=all_pairs,count=len(all_pairs),root_semantics='Root-compatible only, not a complete key witness.'))
 # Recheck all1534 generated children directly, independently of the null builder.
 parent=read(G/'EYE_INPUT1033.json')['ciphertext'];flat=sum(parent,[]);off=[sum(L[:j])for j in range(9)];nullchecks=[]
 for line in(G/'EYE_NULLS1033.jsonl').read_text().splitlines():
  z=json.loads(line);child=z['ciphertext'];cert=z['certificate'];cf=sum(child,[]);mask=[0]*1027;fixed=[0]*1027
  for j,n in enumerate(SHAPE):fixed[off[j]:off[j]+n+1]=[1]*(n+1)
  for h in cert['blocks']:
   for b,start in[(h['i'],h['s']),(h['j'],h['u'])]:
    mask[off[b]+start:off[b]+start+h['n']]=[1]*h['n']
    for pos in[start-1,start+h['n']]:
     if 0<=pos<L[b]:fixed[off[b]+pos]=1
  free=[p for p in range(1027)if not mask[p]and not fixed[p]];per=cert['permutation']
  checks=dict(lengths=list(map(len,child))==L,all_labels=set(cf)==set(range(83)),histograms=all(collections.Counter(a)==collections.Counter(b)for a,b in zip(parent,child)),no_doubles=all(x!=y for row in child for x,y in zip(row,row[1:])),forks=all(lcp(parent[i],parent[j])==lcp(child[i],child[j])for i,j in itertools.combinations(range(9),2)),fixed=all(not f or x==y for f,x,y in zip(fixed,flat,cf)),permutation=sorted(per)==list(range(83)),protected=all(not m or y==per[x]for m,x,y in zip(mask,flat,cf)),blocks=all(pattern(child[h['i']][h['s']:h['t']])==pattern(child[h['j']][h['u']:h['v']])and h['n']-len(set(child[h['i']][h['s']:h['t']]))==h['rich']and sum(x==y for x,y in zip(child[h['i']][h['s']:h['t']],child[h['j']][h['u']:h['v']]))==h['literal']for h in cert['blocks']),changed=sum(x!=y for x,y in zip(flat,cf))>=30,free_changed=sum(flat[p]!=cf[p]for p in free)>=max(1,len(free)//10),seed=cert['seed']==1033900000+4*z['entry'])
  assert all(checks.values())and all(cert['checks'].values());nullchecks.append(z['entry'])
 assert sorted(nullchecks)==list(range(1534))
 write(R/'RECOUNT1033.json',dict(status='PASS',native_process_calls=len(calls),native_packets=packet_count,keyword_roots_checked=keywords,native_inner_seconds=seconds,call_wall_seconds=sum(c['wall_seconds']for c in calls),call_journal=pin(G/'CALLS1033.jsonl'),all_call_pins=True,complete_tiny_sets=sum(s['reduced_sets']for s in controls['summaries']if s['status']=='PASS'),sensitive_faults=len(controls['faults']),witnesses=20,witness_characters=chars,witness_checks=witnesses,census_recount=outcomes,nulls_independently_recertified=len(nullchecks),surviving_pairs=len(all_pairs),scope='Supplied-key synthetic witnesses are not unknown-key recoveries. Every census call is authenticated and recounted from saved packets; separate physical checker covers all survivors and50dead Eye plus50dead null entries per rule. No numerical replay of unrelated jobs.'))
 clock('recount_complete',calls=len(calls),packets=packet_count,characters=chars,nulls=len(nullchecks))
if __name__=='__main__':main()
