"""Frozen fresh legality tightness pilot; all outputs sealed before truth grading."""
from a27_speed946_native import *
from a27_speed946_collect import physical,countwords
from a27_speed946_books import fresh,PILOT_BOOKS

def geometry(ct):
 assert list(map(len,ct))==L
 assert all(ct[i][:n]==ct[j][:n]and ct[i][n]!=ct[j][n]for i,j,n in TREE)
 assert all(x!=y for b in ct for x,y in zip(b,b[1:]))
 assert not any(ct[i][t:t+24]==ct[j][t:t+24]for i,j,f in TREE for t in range(f+1,min(L[i],L[j])-23))
 return True

def structural(ct,seed):
 geometry(ct);protected=[set()for _ in L]
 for i,j,n in TREE:
  protected[i].update(range(n+1));protected[j].update(range(n+1))
 free=[[i for i in range(n)if i not in protected[b]]for b,n in enumerate(L)];rng=random.Random(seed);out=[b[:]for b in ct];accepted=0
 for _ in range(4000):
  b=rng.randrange(9);u,v=rng.sample(free[b],2);out[b][u],out[b][v]=out[b][v],out[b][u]
  if any(a==z for a,z in zip(out[b],out[b][1:])):out[b][u],out[b][v]=out[b][v],out[b][u]
  else:accepted+=1
 geometry(out);assert all(collections.Counter(a)==collections.Counter(b)for a,b in zip(out,ct));assert all(out[b][j]==ct[b][j]for b in range(9)for j in protected[b]);changed=sum(a!=b for a,b in zip(sum(out,[]),sum(ct,[])));assert changed>=30
 return out,dict(seed=seed,accepted_transpositions=accepted,changed_positions=changed,preserves_histograms=True,preserves_openings_values_forks=True,no_adjacent_doubles=True,no_incidental_aligned24=True,protected_positions=sum(map(len,protected)),plan='OPENINGS_ONLY',not_MAPW=True)

def freeze():
 assert read(R/'ENGINE_EQUIVALENCE_A27.json')['label']=='PASS'
 # This rate estimate and scope are frozen before generating any pilot text/key.
 write(R/'PILOT_FREEZE.json',dict(A=27,rules=RULES,plants_per_rule=2,structural_nulls_per_rule=2,books=PILOT_BOOKS,supplied_symbols={r:1 for r in RULES},seedbase=946100000,rule_stride=10000,plant_offsets=[0,100],null_offsets=[300,400],framing='941 R2 OPENINGS_ONLY_WORD_WINDOWS; exact nine lengths and all36 first-fork relations; no MAPW constraint',null='4000 histogram-preserving within-body transpositions outside fixed opening/fork sites; reject adjacent doubles; require >=30 changes; no retries/selections',rate_estimate_words_per_second=400264.18452537636*1.5,estimated_full_work_per_packet=12055685868/27,estimated_search_seconds_all24=24*(12055685868/27)/(400264.18452537636*1.5),cap_seconds_per_packet=180,speedup_stop_rule='Stage2 stop NO_SPEEDUP if paired full-width B2 R_OFF/946 engine aggregate ratio <1.5',outputs_all_sealed_before_grade=True,gate_credit=False,freeze_utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))

def generate():
 from a27_speed946_filler import natural
 e=Engine();rows=[]
 for ri,rule in enumerate(RULES):
  for j,bid in enumerate(PILOT_BOOKS):
   seed=946100000+10000*ri+100*j;pt=natural(27,bid,seed)['plaintext'];k=sample(27,seed+1);ct=physical(pt,k,rule);geometry(ct);parent=f'{rule}_PLANT{j}'
   for kind,case,cipher,answer in [('PLANT',parent,ct,dict(kind='PLANT',key=k,plaintext=pt,book=bid,seed=seed)),('STRUCTURAL',f'{rule}_NULL{j}',None,None)]:
    if cipher is None:cipher,certificate=structural(ct,946100000+10000*ri+300+100*j);answer=dict(kind=kind,certificate=certificate)
    labels,rc=e.labels(cipher,27,rule);ip=G/f'pilot/inputs/{case}.json';ap=G/f'pilot/answers/{case}.json';inp=dict(A=27,rule=rule,ciphertext=cipher,labels=labels,supplied=k['w'][:1]);write(ip,inp);write(ap,answer);fixed=inp['supplied']+[-1]*5;rows.append(dict(case=case,rule=rule,kind=kind,input=str(ip.relative_to(G)),input_sha256=sha(ip),answer=str(ap.relative_to(G)),answer_sha256=sha(ap),full_words=words(27,labels,[-1]*6),pilot_words=words(27,labels,fixed),label_filter=rc))
 write(R/'PILOT_INPUTS.json',dict(rows=rows,freeze_sha256=sha(R/'PILOT_FREEZE.json')))

def solve():
 from a27_speed946_readability import features_v3,accepts_v3,RULE
 e=Engine();seals=[]
 for row in read(R/'PILOT_INPUTS.json')['rows']:
  clock('stage2_pilot_'+row['case']);ip=G/row['input'];assert sha(ip)==row['input_sha256'];inp=read(ip);op=G/f'pilot/outputs/{row["case"]}.json'
  if not op.exists():
   fixed=inp['supplied']+[-1]*5;s=e.search(inp,row['rule'],fixed,cap=min(180,5500-used()));assert not s['stats']['capped'],'PILOT_TIME_LIMIT';assert s['stats']['tested']==countwords(inp['labels'],tuple(fixed),27)
   # Score all distinct complete legal texts after integer enumeration, never prefixes.
   decisions={}
   for h in s['hits']:
    ident=digest(h['plaintext'])
    if ident not in decisions:decisions[ident]=accepts_v3(features_v3(h['plaintext'],27),RULE,27)
   s['v3_acceptance']=decisions;write(op,s)
  seals.append(dict(case=row['case'],output=str(op.relative_to(G)),output_sha256=sha(op),input_sha256=sha(ip)))
  write(R/'PILOT_PROGRESS.json',dict(completed=len(seals),total=24,last=row['case']))
 write(R/'PILOT_SEAL.json',dict(outputs=seals,all_outputs_before_grading=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))

def grade():
 seal=read(R/'PILOT_SEAL.json');assert len(seal['outputs'])==24;rows=[]
 for sr in seal['outputs']:
  row=next(x for x in read(R/'PILOT_INPUTS.json')['rows']if x['case']==sr['case']);assert sha(G/sr['output'])==sr['output_sha256'];s=read(G/sr['output']);assert sha(G/row['answer'])==row['answer_sha256'];a=read(G/row['answer']);inp=read(G/row['input']);texts={digest(h['plaintext']):h['plaintext']for h in s['hits']}
  for h in s['hits']:assert physical(inp['ciphertext'],h['key'],row['rule'],True)==h['plaintext']and physical(h['plaintext'],h['key'],row['rule'])==inp['ciphertext']
  retained=any(h['key']==a.get('key')and h['plaintext']==a.get('plaintext')for h in s['hits'])if row['kind']=='PLANT'else None
  if row['kind']=='PLANT':assert retained
  exact=all(pt==a['plaintext']for pt in texts.values())if row['kind']=='PLANT'else None
  rows.append(dict(rule=row['rule'],case=row['case'],kind=row['kind'],legal_keys=len(s['hits']),distinct_texts=len(texts),truth_retained=retained,all_texts_exact=exact,v3_admitted_keys=sum(s['v3_acceptance'][digest(h['plaintext'])]for h in s['hits']),v3_admitted_texts=sum(s['v3_acceptance'].values()),seconds=s['seconds'],full_words=row['full_words'],pilot_words=row['pilot_words'],output_sha256=sr['output_sha256']))
 rules={}
 for rule in RULES:
  rr=[x for x in rows if x['rule']==rule];tight=all(x['all_texts_exact']if x['kind']=='PLANT'else x['legal_keys']==0 for x in rr);rules[rule]=dict(label='A27_LEGAL_TIGHT'if tight else'A27_LEGAL_LOOSE',plants=[dict(keys=x['legal_keys'],texts=x['distinct_texts'],retained=x['truth_retained'],v3_keys=x['v3_admitted_keys'])for x in rr if x['kind']=='PLANT'],null_keys=[x['legal_keys']for x in rr if x['kind']!='PLANT'],null_v3_keys=[x['v3_admitted_keys']for x in rr if x['kind']!='PLANT'])
 write(R/'TIGHTNESS.json',dict(rules=rules,rows=rows,scope='finite fresh pilot; one keyword symbol supplied; does not prove full unknown-key uniqueness or reject encrypted Gibbs/salad',gate_credit=False,all_outputs_sealed_before_grade=True))
if __name__=='__main__':stage('stage2_'+sys.argv[1],{'freeze':freeze,'generate':generate,'solve':solve,'grade':grade,'books':fresh}[sys.argv[1]])
