"""Conditional synthetic-only pricing of four smallest compatible action priors."""
from cll988_common import *
from cll988_fallback_models import *
from cll988_fallback_build import build
from cll988_source import packet,provenance
from cll988_controls import geometry
from cll988_ladder import buildnull
from cll988_nulls import null904
SW=[24,24,24,5,9,5,40,40,40]
def legacy_action():
 s=(ROOT/'scripts/m61_models.py').read_text();s=s[s.index('def action('):s.index('def draw_key(')]
 ns=dict(RANKS=list(range(0,54,2)),COMP=[p for p in range(83)if p not in range(0,54,2)],initial=lambda m,r:None)
 exec(s,ns);return ns['action']
OLD_ACTION=legacy_action()
def independent_physical(model,w,q,pt,ct):
 assert sorted(q)==list(range(83));x,k=w[:2];count=0
 if model in ['M63_G1','M62_K1']:
  alphabet=list(dict.fromkeys([x,k]+list(range(27))))if model=='M62_K1'else list(range(27))
  readers=[alphabet.index(a)+1 for a in range(27)];H=chart(readers)
 else:H=chart([2*((a+k)%27)for a in range(27)])
 for text,observed in zip(pt,ct):
  positions=[H[p]for p in q]
  for a,y in zip(text,observed):
   assert positions[y]==H[3*a]
   if model in ['M63_G1','M62_K1']:positions=[(p-readers[a])%83 for p in positions]
   else:
    P,_=OLD_ACTION(model[4:],x,None,(a+k)%27);iv=[0]*83
    for dst,src in enumerate(P):iv[src]=dst
    positions=[iv[p]for p in positions]
   count+=1
 return count

def verify_tables():
 cells=0
 for row in CATALOG:
  model=row['id']
  for w in itertools.product(*row['domains']):
   for a in range(27):
    got=pull(model,w,a)
    if model in ['M61_A1','M61_A4']:
     H=chart([2*((b+w[1])%27)for b in range(27)]);P,_=OLD_ACTION(model[4:],w[0],None,(a+w[1])%27);inv={p:i for i,p in enumerate(H)};want=tuple(inv[P[H[p]]]for p in range(83))
    else:
     aa=list(dict.fromkeys([w[0],w[1]]+list(range(27))))if model=='M62_K1'else list(range(27));inc=[aa.index(b)+1 for b in range(27)];H=chart(inc);inv={p:i for i,p in enumerate(H)};want=tuple(inv[(H[p]+inc[a])%83]for p in range(83))
    assert got==want,(model,w,a);cells+=83
 return dict(cells=cells,original_M61_equations_match=True,additive_conjugacy_checked=True)

def call(name,model,ct,crib,cap=120):
 check_new(cap);row=next(x for x in CATALOG if x['id']==model);dom=row['domains'];args=[83,27,9,27,cap,1000,0,0,-1]
 for d in dom:args +=[len(d)]+d
 args +=[-1]*83
 for b,c in zip(ct,crib):args +=[len(b),len(c)]+b+c
 ip=G/'inputs'/(name+'.in');op=G/'outputs'/(name+'.jsonl');ip.write_text(' '.join(map(str,args))+'\n');start=time.monotonic()
 with ip.open()as fi,op.open('w')as fo:p=subprocess.run([str(G/'fallback_engine'),str(G/(model+'.actions'))],stdin=fi,stdout=fo,stderr=subprocess.PIPE,text=True,timeout=cap+30)
 assert p.returncode==0,p.stderr
 rows=[json.loads(x)for x in op.read_text().splitlines()];s=rows[-1];hs=rows[:-1];s.update(name=name,model=model,wall_seconds=time.monotonic()-start,input_sha256=sha(ip),output_sha256=sha(op),domain=row['keys'],original=True,engine_sha256=sha(G/'fallback_engine'),cap_seconds=cap,N=83,A=27,base=27)
 if s['exhaustive']:assert s['words']==row['keys']
 append(R/'CALLS988.jsonl',s)
 # All nominal completions are checked for bijection. Reuse physical proof for
 # keys differing only at labels absent from this ciphertext: those cards never
 # emit, so their distinct legal completion cannot affect the observed path.
 proofs=set()
 for h in hs:
  observed=sorted(set(flatten(ct)));signature=(tuple(h['w']),tuple(h['q'][y]for y in observed),tuple(map(tuple,h['text'])))
  assert sorted(h['q'])==list(range(83))
  if signature not in proofs:independent_physical(model,h['w'],h['q'],h['text'],ct);proofs.add(signature)
  assert all(b[:len(c)]==c for b,c in zip(h['text'],crib))
 print(name,s['status'],s['hits'],round(s['wall_seconds'],3),flush=True);return s,hs

def main():
 clock('stage5_fallback_before');d=read(R/'DIAGNOSTIC988.json');assert d['label']=='LOOKAHEAD_NO_GAIN'or((R/'LADDER988.json').exists()and read(R/'LADDER988.json')['label']=='STILL_LONG')
 worst=32*120;reserve=600
 write(R/'STAGE5_PRICE988.json',dict(calls=32,cap_seconds=120,worst_solver_seconds=worst,extra_build_replay_closeout_reserve=reserve,awake_seconds=elapsed(),machine_seconds=used(),admitted=elapsed()+worst+reserve<14400 and used()+worst+reserve<18000))
 assert elapsed()+worst+reserve<14400 and used()+worst+reserve<18000
 build_receipt=build();buildnull()
 priorpaths=['scripts/lfn981_engine.cpp','scripts/m61_models.py','scripts/m62_models.py','scripts/m63_models.py']+[x['prior']for x in CATALOG]
 write(R/'FALLBACK_FREEZE988.json',dict(catalog=CATALOG,cap_seconds=120,witness_limit=1000,witness_limit_rule='WITNESS_LIMIT is UNKNOWN; full-text calls have at most729 representatives so cannot hit this buffer bound',plants=2,nulls=2,tests=['whole plaintext','SW211'],seeds='source988500000+100*model_index+i; key988510000+100*model_index+i; null988520000+100*model_index+4*i',source='981 pilot public normalized books31003,31004; new windows; not fresh gate books',key_prior='All nominal memoryless action keywords after absorbing initial naming and offset into fully free83card names; G1/G2 coincide exactly under free naming and count once',selection='numeric keyword then naming, no language model',eligibility='Only one-output-per-letter, memoryless reset deck actions fit unchanged981 DFS. Stateful and variable-rate prior machines are not swapped into an incompatible engine.',order='ascending nominal action key size, then earlier marathon then model ID; G1/G2 alias counted once',labels='W_TIGHT if2/2 exhaustive true keyword/exact text and both nulls empty; otherwise W_SLOW; SW_RECOVERS if2/2 exact, both nulls empty; no owner gate or Eye credit',build=build_receipt,pins={p:sha(ROOT/p)for p in priorpaths}))
 checks=verify_tables();embeddings=[embedding_control(row['id'],988530000+100*j+i)for j,row in enumerate(CATALOG)for i in range(2)];tables=[write_table(row['id'],G/(row['id']+'.actions'))for row in CATALOG];write(R/'FALLBACK_CONTROLS988.json',dict(status='PASS',table_checks=checks,embeddings=embeddings,tables=tables))
 prior=ROOT/'results/leading_free_naming_981_20261103/generated/books'
 for bid in [31003,31004]:
  src=prior/f'A27_{bid}.txt';assert src.exists()
  metadata=next(x for x in read(ROOT/'results/leading_free_naming_981_20261103/SOURCES.json')['rows']if x['book']==bid)
  assert sha(src)==metadata['normalized_sha256'];(G/'books'/src.name).write_bytes(src.read_bytes())
 prepared=[];certs=[]
 for j,row in enumerate(CATALOG):
  model=row['id']
  for i,bid in enumerate([31003,31004]):
   name=f'fb_{model}_{i}';source=packet('A27',bid,988500000+100*j+i);geometry(source['plaintext'],source['pairs']);provenance(source)
   rng=random.Random(988510000+100*j+i);w=[rng.choice(d)for d in row['domains']];q=list(range(83));rng.shuffle(q);ct=encode(model,w,q,source['plaintext']);independent_physical(model,w,q,source['plaintext'],ct);validate_framing(ct);assert all(x!=y for b in ct for x,y in zip(b,b[1:]))
   null,cert=null904(ct,988520000+100*j+4*i,source['pairs']);assert null is not None,cert;certs.append(dict(model=model,plant=i,**cert))
   write(G/'answers'/(name+'.json'),dict(source=source,w=w,q=q,model=model));prepared.append(dict(name=name,model=model,i=i,ct=ct,null=null,whole=source['plaintext'],sw=[b[:n]for b,n in zip(source['plaintext'],SW)]))
 write(G/'inputs'/'fallback_packets.json',prepared);write(R/'FALLBACK_NULL_CERTIFICATES988.json',certs);write(R/'FALLBACK_INPUT_SEAL988.json',dict(inputs_sha256=sha(G/'inputs'/'fallback_packets.json'),answers={p['name']:sha(G/'answers'/(p['name']+'.json'))for p in prepared},before_solving=True))
 calls=[]
 for p in prepared:
  for rung in ['whole','sw']:
   for kind in ['plant','null']:
    name=p['name']+'_'+rung+'_'+kind;s,h=call(name,p['model'],p['ct']if kind=='plant'else p['null'],p[rung]);calls.append(dict(parent=p['name'],rung=rung,kind=kind,summary=s))
  clock('stage5_model_plant_checkpoint',model=p['model'],plant=p['i'])
 write(R/'FALLBACK_OUTPUT_SEAL988.json',dict(outputs={r['summary']['name']:r['summary']['output_sha256']for r in calls},before_grade=True))
 rows=[]
 for row in CATALOG:
  model=row['id'];rr=[r for r in calls if r['summary']['model']==model];results=[]
  for r in rr:
   s=r['summary'];ans=read(G/'answers'/(r['parent']+'.json'));hs=[json.loads(x)for x in(G/'outputs'/(s['name']+'.jsonl')).read_text().splitlines()][:-1];selected=min(hs,key=lambda x:(x['w'],x['q']))if hs else None
   exact=selected is not None and selected['text']==ans['source']['plaintext']and s['exhaustive'];truth=any(x['w']==ans['w']and x['text']==ans['source']['plaintext']for x in hs)
   assert not(s['exhaustive']and r['kind']=='plant'and not truth),'truth keyword lost'
   results.append(dict(rung=r['rung'],kind=r['kind'],call=s['name'],exact=exact,truth_keyword_survives=truth,keys=s['hits'],status=s['status'],seconds=s['wall_seconds']))
  whole=[x for x in results if x['rung']=='whole'];sw=[x for x in results if x['rung']=='sw'];wholeok=all(x['exact']and x['truth_keyword_survives']if x['kind']=='plant'else x['status']=='EMPTY'for x in whole);swok=all(x['exact']if x['kind']=='plant'else x['status']=='EMPTY'for x in sw)
  rows.append(dict(model=model,name=row['name'],action_keywords=row['keys'],whole_label='W_TIGHT'if wholeok else'W_SLOW',sw_label='SW_RECOVERS'if swok else'SW_SLOW',results=results))
 write(R/'FALLBACK988.json',dict(rows=rows,calls=len(calls),owner_gate_credit=0,eye_calls=0))
 clock('stage5_checkpoint',models=len(rows),calls=len(calls))
if __name__=='__main__':main()
