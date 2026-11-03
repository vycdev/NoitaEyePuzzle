"""Independent sealed-output accounting. No search/physical-engine imports."""
import collections,hashlib,json,pathlib,sys,datetime
ROOT=pathlib.Path(__file__).resolve().parents[1];OUT=ROOT/'results/fn_redteam_976_20261103';GEN=OUT/'generated'
OLD=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/free_naming_crib_972_20261103');DATA=OLD/'generated'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_text())
def key(h):return(tuple(h.get('w',h.get('word'))),tuple(h['q']),tuple(map(tuple,h.get('text',h.get('plaintext')))))
def save(p,o):p.write_text(json.dumps(o,sort_keys=True,indent=2)+'\n')

def run():
 pins=load(OUT/'PINS.json')['files'];pin_fail=[p for p,r in pins.items()if sha(pathlib.Path(p))!=r['sha256']];assert not pin_fail,pin_fail
 supplement=load(OUT/'PIN_SUPPLEMENT976.json')['files']
 for p,r in supplement.items():assert sha(pathlib.Path(p))==r['sha256'],('supplemental reference pin',p)
 freeze=load(OUT/'LADDER_FREEZE976.json')
 for p,h in freeze['files'].items():assert sha(ROOT/p)==h,('changed frozen solver',p)
 calls=[json.loads(s)for s in (OUT/'CALLS.jsonl').read_text().splitlines()]if(OUT/'CALLS.jsonl').exists()else[]
 final={r['name']:r for r in calls};receipts=[];witnesses=0;unique_texts=set()
 for name,r in final.items():
  f=GEN/(name+'.jsonl');assert sha(f)==r['output_sha256'],name
  ip=GEN/(name+'.in');assert sha(ip)==r['input_sha256'],name
  it=iter(ip.read_text().split());N,A,R,B=int(next(it)),int(next(it)),int(next(it)),int(next(it));cap=float(next(it));lim=int(next(it));mode=int(next(it));mutant=int(next(it));domains=[]
  for _ in range(6):domains.append([int(next(it))for _ in range(int(next(it)))])
  fixed=[int(next(it))for _ in range(N)];bodies=[];cribs=[]
  for _ in range(B):n,k=int(next(it)),int(next(it));bodies.append([int(next(it))for _ in range(n)]);cribs.append([int(next(it))for _ in range(k)])
  assert next(it,None)is None
  if any(name.endswith('_'+str(c)+'_truth')for c in [60,600,1800]):
   expected=([A]*6 if R in [0,5]else[12]*6 if R==1 else[3]*3+[4]*3 if R==2 else[13]*6 if R==3 else[16]*6)
   assert N==83 and A in [27,30]and B==9 and mode==0 and mutant==0 and fixed==[-1]*83 and domains==[list(range(n))for n in expected],('unknown-key input audit',name)
   assert list(map(len,cribs))==[24,24,24,5,9,5,20,20,20],('one-opening-only input audit',name)
   source_name=name.rsplit('_',2)[0];source_input=load(DATA/'inputs'/(source_name+'.json'));answer=load(DATA/'answers'/(source_name+'.json'))['source']['plaintext']
   assert bodies==source_input['ciphertext']and cribs==[b[:n]for b,n in zip(answer,[24,24,24,5,9,5,20,20,20])],('frozen packet/crib audit',name)
  rows=[json.loads(s)for s in f.read_text().splitlines()];s=rows.pop();assert s['summary'];assert len(rows)==s['hits']==r['hits'];assert len(rows)==s['leafchecks'];seen=set()
  for h in rows:
   assert sorted(h['q'])==list(range(N));assert all(v in d for v,d in zip(h['w'],domains));assert all(v<0 or h['q'][l]==v for l,v in enumerate(fixed))
   assert len(h['text'])==B and all(len(t)==len(c)for t,c in zip(h['text'],bodies));assert all(t[:len(c)]==c for t,c in zip(h['text'],cribs));assert all(0<=a<A for t in h['text']for a in t)
   kk=key(h);assert kk not in seen;seen.add(kk);unique_texts.add(kk[2]);witnesses+=1
  assert r['external_reencrypt']==len(rows)
  if s['exhaustive']and'covered_words'in s:assert s['covered_words']==s['totalwords']
  receipts.append({'name':name,'status':s['status'],'keys':len(rows),'texts':len({k[2]for k in seen}),'output_sha256':sha(f)})
 controls=load(OUT/'CONTROLS.json');control_certificates=[]
 for c in controls['reduced']:
  name='small'+str(c['case'])if isinstance(c['case'],int)else c['case']
  rr=[json.loads(x)for x in(GEN/(name+'.jsonl')).read_text().splitlines()];ss=rr.pop();keys={key(h)for h in rr}
  assert ss['exhaustive']and len(keys)==c['keys'],name
  if 'set_sha256'in c:assert hashlib.sha256(repr(sorted(keys)).encode()).hexdigest()==c['set_sha256'],name
  control_certificates.append({'name':name,'keys':len(keys),'exhaustive':True,'saved_oracle_hash_checked':'set_sha256'in c})
 assert len(controls['faults'])==3 and all(f['caught']for f in controls['faults'])
 assert final['fault_baseline']['hits']==1 and all(final['fault'+str(j)]['hits']==0 for j in [1,2,3])
 # Compare the actual saved complete sets with 972; no score/count proxy.
 replay=load(OUT/'REPLAY.json')if(OUT/'REPLAY.json').exists()else{'rows':[]};rep=[]
 for row in replay['rows']:
  if row['kind']!='truth':continue
  name=row['name'];new=GEN/(name+'_replay2x.jsonl');old=DATA/'outputs'/(name+'_2x.json');a=[json.loads(x)for x in new.read_text().splitlines()];s=a.pop();expected=load(old)['hits'];equal={key(x)for x in a}=={key(x)for x in expected}
  rep.append({'plant':name,'exact_key_and_text_set_equal':equal,'exhaustive':s['exhaustive'],'expected':len(expected),'actual':len(a)})
  if s['exhaustive']:assert equal,('DISAGREES',name)
 # Recount every referenced synthetic null's elementary certificates from
 # the immutable parent and null arrays, rather than trusting recorded flags.
 nulls=[];plant_certificates=[]
 names=sorted({r['name'][:-6]for r in load(OUT/'POWER.json')['rows']});assert len(names)==24
 for name in names:
  R,AA,pi=name.split('_');A=int(AA[1:]);parent=load(DATA/'inputs'/(name+'.json'))['ciphertext'];ans=load(DATA/'answers'/(name+'.json'));pilot=load(OLD/f'PILOT_{R}_A{A}.json')['plants'][int(pi)]
  source=ans['source'];pt=source['plaintext'];framing=0
  for i in range(9):
   for k in range(i+1,9):
    f=24 if i<3 and k<3 else 2 if i<3 else 20 if i>=6 else 9 if i in(4,6,7,8)and k in(4,6,7,8)else 5
    assert pt[i][:f]==pt[k][:f]and pt[i][f]!=pt[k][f]and parent[i][:f]==parent[k][:f]and parent[i][f]!=parent[k][f];framing+=1
  def pattern(a):
   d={};return[d.setdefault(v,len(d))for v in a]
  for field in ['pairs','contexts','history']:
   assert len(source[field])==18
   for b,s,c,t,n in source[field]:
    assert pt[b][s:s+n]==pt[c][t:t+n]
    if field!='history':assert pattern(parent[b][s:s+n])==pattern(parent[c][t:t+n])
  pc={'plant':name,'openings':framing,'copies34':18,'context37':18,'plain_history40':18}
  assert all(pilot['certificate'][k]==pc[k]for k in ['openings','copies34','context37','plain_history40']);plant_certificates.append(pc)
  for j in range(2):
   null=load(DATA/'inputs'/(name+f'_null{j}.json'))['ciphertext'];cert=pilot['nulls'][j]['certificate'];lengths=[24,24,24,5,9,5,20,20,20]
   assert len(null)==len(parent)==9
   assert all(len(a)==len(b)and collections.Counter(a)==collections.Counter(b)for a,b in zip(parent,null))
   assert all(a[:n+1]==b[:n+1]for a,b,n in zip(parent,null,lengths))
   assert all(all(x!=y for x,y in zip(a,a[1:]))for a in null)
   perm=cert['permutation'];assert sorted(perm)==list(range(83))
   for b,s,c,t,n in ans['source']['pairs']:
    assert null[b][s:s+n]==[perm[v]for v in parent[b][s:s+n]]and null[c][t:t+n]==[perm[v]for v in parent[c][t:t+n]]
   for witness in cert['witnesses']:
    for b,s in zip(witness['body_pair'],witness['starts']):
     lo=max(0,s-1);hi=min(len(parent[b]),s+witness['length']+1)
     assert null[b][lo:hi]==[perm[v]for v in parent[b][lo:hi]],('protected isomorph and border',name,j)
   nulls.append({'plant':name,'null':j,'histograms_openings_forks_no_doubles_and_18_copies':True,'planted_pairs':len(ans['source']['pairs']),'protected_witnesses_and_borders':len(cert['witnesses']),'global_renaming':perm!=list(range(83)),'original_label':cert['label']})
 # Stage2 summaries and post-seal grades are recomputed from the saved arrays.
 ladder=load(OUT/'LADDER.json')if(OUT/'LADDER.json').exists()else{'rows':[]};grades=[]
 for r in ladder['rows']:
  name=r['name'];rows=[json.loads(x)for x in (GEN/(name+'.jsonl')).read_text().splitlines()][:-1]
  truth=load(DATA/'answers'/(r['plant']+'.json'))['source']['plaintext']
  correct=[sum(a==b for x,y in zip(h['text'],truth)for a,b in zip(x,y))for h in rows]
  assert correct==r['correct'];grades.append({'name':name,'correct':correct,'exhaustive':r['exhaustive']})
 result={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS','pin_files':len(pins),'pin_mismatches':pin_fail,'sealed_calls':len(final),'sealed_witnesses':witnesses,'distinct_texts_across_calls':len(unique_texts),'calls':receipts,'replay':rep,'null_certificates':nulls,'ladder_grades':grades,'scope':'No engine or source-model import. Exact saved-key/text sets, byte hashes, domains, injections, crib predicates, census counts, grades and elementary null invariants are recounted. Physical replay was independently performed per witness by the runner.'}
 result['control_certificates']=control_certificates;result['injected_fault_certificates']=3;result['plant_certificates']=plant_certificates;result['supplemental_reference_pins']=len(supplement)
 save(OUT/'RECOUNT.json',result)
 manifest=[]
 for f in sorted(GEN.rglob('*')):
  if f.is_file():manifest.append({'path':str(f.relative_to(ROOT)),'bytes':f.stat().st_size,'sha256':sha(f)})
 save(OUT/'GENERATED_MANIFEST.json',{'files':manifest,'bytes':sum(x['bytes']for x in manifest)})
 print(json.dumps({k:result[k]for k in ['status','pin_files','sealed_calls','sealed_witnesses','distinct_texts_across_calls']}))
if __name__=='__main__':run()
