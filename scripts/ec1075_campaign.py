"""Sealed public-prose controls and one frozen Eye census per admitted recipe."""
from ec1075_run import *
# Copy the exact independent1065 synthetic geometry without importing its I/O.
_tree=ast.parse((ROOT/'scripts/rt1065_controls.py').read_text())
_nodes=[n for n in _tree.body if isinstance(n,ast.FunctionDef)and n.name in ['opening','lcp','plaintext'] or isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='COPIES'for t in n.targets)]
exec(compile(ast.Module(body=_nodes,type_ignores=[]),'pinned1065_synthetic_geometry1075','exec'),globals())

def pushed(p):
 p=Path(p);rel=str(p.relative_to(ROOT));raw=subprocess.check_output(['git','show','origin/main:'+rel]);assert hashlib.sha256(raw).hexdigest()==sha(p),f'Not pushed: {rel}'

def fetch(bid):
 p=G/f'books/pg{bid}.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
 if not p.exists():
  with urllib.request.urlopen(url,timeout=30)as f:p.write_bytes(f.read())
 raw=p.read_bytes();s=raw.decode('utf-8-sig');title=re.search(r'^Title:\s*(.+)',s,re.M);language=re.search(r'^Language:\s*(.+)',s,re.M)
 start=re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*\n',s);end=re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK',s);assert start and end
 body=unicodedata.normalize('NFKD',s[start.end():end.start()].lower()).encode('ascii','ignore').decode();norm=re.sub('[^a-z]+',' ',body).strip();assert len(norm)>25000,'Source too short'
 np=G/f'books/A27_{bid}.txt';np.write_text(norm)
 long_lines=sum(len(z)>55 for z in body.splitlines());nonempty=sum(bool(z.strip())for z in body.splitlines());prose_ratio=long_lines/max(1,nonempty)
 return dict(book=bid,title=title[1].strip()if title else None,language=language[1].strip()if language else None,url=url,raw=pin(p),normalized=pin(np),collapsed_sha256=hashlib.sha256(norm.replace(' ','').encode()).hexdigest(),normalized_newline_sha256=hashlib.sha256((norm+'\n').encode()).hexdigest(),characters=len(norm),long_line_fraction=prose_ratio)
from ec1075_stage0 import STAGE1,STAGE2,STAGE3,ACTIVE

def settings(m):return next(r for r in read(R/'FREEZE1075.json')['models']if r['machine']==m)
def opening_ok(text):return len(text)==9 and all(lcp(text[i],text[j])==opening(i,j)for i,j in itertools.combinations(range(9),2))
def sources(m,stage):
 records=read(R/'RESERVATIONS1075.json')['books'];candidates=[r['book']for r in records if r['machine']==m and r['role']==stage+'_candidate'];prior=read(G/'foreign_union1075.json');old=set(prior['hashes']);used=set(prior['ids']);selected=[];rejected=[]
 for bid in candidates:
  assert bid not in used
  try:
   row=fetch(bid);hs={row['raw']['sha256'],row['normalized']['sha256'],row['collapsed_sha256'],row['normalized_newline_sha256']};assert not hs&old,'Prior source hash collision';assert row['language']=='English','Not English';assert row['long_line_fraction']>=.45,'Insufficient prose formatting'
   selected.append(row);print('source',m,stage,bid,row['title'],flush=True)
   if len(selected)==4:break
  except Exception as e:rejected.append(dict(book=bid,error=repr(e)));print('source skip',bid,str(e),flush=True)
 write(R/f'{m}_{stage.upper()}_SOURCE_FREEZE1075.json',dict(before_plants=True,books=selected,used_ids=[b['book']for b in selected],rejected=rejected,required=4,hashes_disjoint=True,seed_base=settings(m)[stage+'_seed_base']))
 assert len(selected)==4,f'Only{len(selected)}usable books; no cohort plant created'
 return selected

def prepare(m,stage):
 clock('prepare',machine=m,cohort=stage);sf=R/f'{m}_{stage.upper()}_INPUT_SEAL1075.json';assert not sf.exists(),'No cohort redraw';pushed(R/'FREEZE1075.json');pushed(R/'IMPLEMENTATION_FREEZE1075.json')
 book_rows=sources(m,stage);source_path=R/f'{m}_{stage.upper()}_SOURCE_FREEZE1075.json';checkpoint(f'{m} {stage} source-only freeze before plants')
 base=settings(m)[stage+'_seed_base'];cores=next(r for r in read(ROOT/'results/exact_census_1070_20261105/CONTROLS1070.json')['machines']if r['machine']==m).get('lawful_core_keys');cases=[]
 for i,b in enumerate(book_rows):
  seed=base+i;rng=random.Random(seed);text,windows=plaintext(seed,(ROOT/b['normalized']['path']).read_text());assert opening_ok(text)
  draw=None
  if m in STAGE3:
   draw=draw_nominal(m,text,seed+2000)
   if draw['key']is None:
    write(R/f'{m}_{stage.upper()}_GENERATION_FAILURE1075.json',dict(seed=seed,book=b['book'],draw=draw,source_freeze=pin(source_path),reason='No actual-double-free nominal key in frozen1000000draw budget; no plant/source redraw'))
    raise RuntimeError('Frozen key-conditioning draw budget exhausted')
   key=draw['key'];cipher=draw['ciphertext'];assert physical(m,key,text)==cipher
  else:key=rng.choice(cores)+rng.randrange(83)if m in NA else rng.randrange(DOMAINS[m]);cipher=physical(m,key,text)
  pi=list(range(83));random.Random(seed+1000).shuffle(pi);null=[[pi[y]for y in row]for row in cipher]
  inp=G/f'{m}/{stage}/plant_{i}.json';ans=G/f'{m}/{stage}/answer_{i}.json';nul=G/f'{m}/{stage}/null_{i}.json'
  write(inp,dict(ciphertext=cipher));write(ans,dict(key=key,plaintext=text,book=b['book'],windows=windows,conditioning_draws=draw['draws']if draw else None));write(nul,dict(ciphertext=null))
  cases.append(dict(i=i,seed=seed,book=b['book'],plant=pin(inp),answer=pin(ans),null=pin(nul),null_seed=seed+1000,doubles=sum(a==b for row in cipher for a,b in zip(row,row[1:])),opening_forks=36))
 write(sf,dict(machine=m,cohort=stage,cases=cases,source_freeze=pin(source_path),engine=pin(G/'ec1075_engine'),blinding='Same-executor procedural, solver sees ciphertext only; eight outputs pushed before answers reopen.'))
 checkpoint(f'{m} {stage} seal inputs before solver');return cases

def score(w):
 from ec1075_readability import features
 return features(w['text'])['score']
def selected(m,obj):
 if not obj.get('witnesses'):return None
 return min(obj['witnesses'],key=lambda w:(-score(w),w['key']))if m in STAGE2 else obj['witnesses'][0]
def safe_solve(m,cipher,label,**kw):
 clock('before_call',machine=m,label=label)
 try:return solve(m,cipher,label,**kw)
 except subprocess.TimeoutExpired as e:
  obj=dict(status='UNKNOWN_TIME_CAP',legal_keys=None,text=[],witnesses=[]);out=G/'outputs'/f'{label}_CAP.json';write(out,obj);ip=G/'inputs'/f'{label}.txt';call=dict(output=pin(out),input=pin(ip)if ip.exists()else None,lo=kw.get('lo',0),hi=kw.get('hi',DOMAINS[m]),seconds=float(e.timeout),status='UNKNOWN_TIME_CAP',machine=m,label=label,coverage_credit=0);return obj,call

def certify(m,obj,w,ans,cipher):
 if obj['status']!='COMPLETE' or not w:return dict(success=False,correct=0,total=sum(L),capped=obj['status']!='COMPLETE',legal_keys=obj['legal_keys'],residual_certificate=[])
 truth=next((x for x in obj['witnesses']if x['key']==ans['key']),None);truth_in=truth is not None and truth['text']==ans['plaintext'];replay=physical(m,w['key'],w['text'])==cipher
 if truth_in:assert physical(m,truth['key'],truth['text'])==cipher
 residual=[dict(body=i,offset=j,truth=a,selected=b,true_witness_key=ans['key'],selected_witness_key=w['key'])for i,(x,y)in enumerate(zip(ans['plaintext'],w['text']))for j,(a,b)in enumerate(zip(x,y))if a!=b]
 correct=sum(L)-len(residual);unique=len({json.dumps(x['text'])for x in obj['witnesses']})==1
 certified=truth_in and replay and all(truth['text'][x['body']][x['offset']]!=w['text'][x['body']][x['offset']]for x in residual)
 return dict(success=correct>=.98*sum(L)and certified and (not unique or correct==sum(L)),correct=correct,total=sum(L),exact=correct==sum(L),truth_in_complete_witness_set=truth_in,selected_key=w['key'],true_key=ans['key'],reencrypts_all9=replay,unique_plaintext=unique,legal_keys=obj['legal_keys'],residuals_certified=certified,residual_certificate=residual,certificate_proof='For this finite machine, engine enumerated every paid key under frozen legality; true and selected keys both occur. Independent physical forward implementation re-encrypts all9bodies identically. Each listed coordinate differs between these two lawful witnesses, proving it lies in the same ciphertext-equivalence class.',capped=False)

def cohort(m,stage):
 cases=prepare(m,stage);calls=[]
 for row in cases:
  for kind in ['plant','null']:
   obj,call=safe_solve(m,read(ROOT/row[kind]['path'])['ciphertext'],f'{m}_{stage}_{kind}_{row["i"]}');w=selected(m,obj)
   selection=G/'outputs'/f'{m}_{stage}_{kind}_{row["i"]}_SELECT.json';write(selection,dict(selected=w,selector=settings(m)['selector'],score=score(w)if w and m in STAGE2 else None));calls.append(dict(i=row['i'],kind=kind,call=call,selection=pin(selection)));print('cohort',m,stage,kind,row['i'],obj['legal_keys'],round(call['seconds'],3),flush=True)
 seal=R/f'{m}_{stage.upper()}_OUTPUT_SEAL1075.json';write(seal,dict(machine=m,cohort=stage,calls=calls,all_outputs_and_selections_sealed_before_answers=True,utc=dt.datetime.now(dt.timezone.utc).isoformat()));checkpoint(f'{m} {stage} push all8outputs before answer reveal');pushed(seal)
 clock('reveal',machine=m,cohort=stage);rows=[]
 for row in cases:
  ans=read(ROOT/row['answer']['path']);cts={r['kind']:r for r in calls if r['i']==row['i']};obj=read(ROOT/cts['plant']['call']['output']['path']);nul=read(ROOT/cts['null']['call']['output']['path']);w=read(ROOT/cts['plant']['selection']['path'])['selected'];cipher=read(ROOT/row['plant']['path'])['ciphertext'];c=certify(m,obj,w,ans,cipher);c.update(i=row['i'],book=row['book'],null_legal_keys=nul['legal_keys'],null_silent=nul['legal_keys']==0);rows.append(c)
 successes=sum(r['success']for r in rows);nulls=sum(not r['null_silent']for r in rows);result=dict(machine=m,cohort=stage,passed=successes>=3 and nulls==0,successes=successes,null_emitting_or_unknown_cases=nulls,rows=rows,input_seal=pin(R/f'{m}_{stage.upper()}_INPUT_SEAL1075.json'),output_seal=pin(seal));write(R/f'{m}_{stage.upper()}1075.json',result);checkpoint(f'{m} {stage} owner-rule{successes}of4 null-nonsilent{nulls}');return result

def draw_nominal(m,text,seed):
 data=str(len(text))+'\n'+'\n'.join(str(len(b))+' '+' '.join(map(str,b))for b in text)+'\n';r=subprocess.run([str(G/'ec1075_draw'),m,str(seed)],input=data,text=True,capture_output=True,timeout=180,check=True);obj=json.loads(r.stdout);return obj

def load_eye(m):
 assert not(R/f'{m}_EYE_ACCESS1075.json').exists(),'One Eye access only';pushed(R/f'{m}_GATE1075.json');assert read(R/f'{m}_GATE1075.json')['passed']
 write(R/f'{m}_EYE_ACCESS1075.json',dict(status='STARTED',runs=0,utc=dt.datetime.now(dt.timezone.utc).isoformat(),gate=pin(R/f'{m}_GATE1075.json')))
 candidates=['results/redteam_invariant_1065_20261105/generated/packet1065.json','results/eye_framing_redteam_959_20261103/generated/EYE_INPUT.json']
 for root in [ROOT,ROOT.with_name('NoitaEyePuzzle')]:
  for rel in candidates:
   p=root/rel
   if p.exists():
    raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()==PACKET_SHA;return json.loads(raw)['ciphertext'],dict(source_path=str(p),packet_sha256=PACKET_SHA)
 raw=(ROOT/'data/derived/messages.json').read_bytes();assert hashlib.sha256(raw).hexdigest()=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08';source=json.loads(raw)['messages'];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];ct=[source[n]['values'][1:]for n in names];assert hashlib.sha256((json.dumps(dict(ciphertext=ct),sort_keys=True,indent=2)+'\n').encode()).hexdigest()==PACKET_SHA;return ct,dict(source='public raw canonical933fallback',packet_sha256=PACKET_SHA)

def eye(m):
 clock('eye_stage',machine=m);pushed(R/f'{m}_GATE1075.json');assert read(R/f'{m}_GATE1075.json')['passed'];impl=read(R/'IMPLEMENTATION_FREEZE1075.json');assert sha(G/'ec1075_engine')==impl['engine']['sha256']
 write(R/f'{m}_EYE_FREEZE1075.json',dict(machine=m,domain=DOMAINS[m],engine=pin(G/'ec1075_engine'),gate=pin(R/f'{m}_GATE1075.json'),packet_sha256=PACKET_SHA,runs=1,nulls_first=True,cap_seconds=settings(m)['cap_seconds'],selector=settings(m)['selector'],legality=settings(m)['admissibility']));checkpoint(f'{m} passing gate and single Eye freeze')
 ct,access=load_eye(m);assert list(map(len,ct))==L and opening_ok(ct);assert all(a!=b for row in ct for a,b in zip(row,row[1:]));nulls=[]
 for i in range(4):
  seed=settings(m)['eye_null_seed_base']+i;pi=list(range(83));random.Random(seed).shuffle(pi);child=[[pi[y]for y in row]for row in ct];obj,call=safe_solve(m,child,f'{m}_eye_null_{i}');nulls.append(dict(i=i,seed=seed,common_permutation=pi,legal_keys=obj['legal_keys'],call=call))
 seal=R/f'{m}_EYE_NULL_SEAL1075.json';emitting=sum(bool(n['legal_keys'])for n in nulls);unknown=any(n['legal_keys']is None for n in nulls);write(seal,dict(machine=m,nulls=nulls,outputs_sealed_before_parent=True,emitting_cases=emitting,unknown=unknown));checkpoint(f'{m} four sealed Eye-parent nulls')
 if emitting or unknown:
  result=dict(machine=m,verdict='NULL_LOOSE'if emitting>1 else'NULL_NONEMPTY_OR_UNKNOWN',legal_keys=None,eye_seconds=None,nulls=pin(seal));write(R/f'{m}_EYE1075.json',result);checkpoint(f'{m} null rule blocks parent');return result
 clock('unique_eye_parent_call',machine=m);obj,call=safe_solve(m,ct,f'{m}_eye_parent');texts=[]
 # Seal the complete legal set before any language inspection.
 keyseal=R/f'{m}_EYE_KEY_SEAL1075.json';write(keyseal,dict(machine=m,call=call,complete_legal_set_sealed=True));checkpoint(f'{m} seal unique Eye census keyset before text review')
 for w in obj['witnesses']:
  assert physical(m,w['key'],w['text'])==ct
  from ec1075_readability import features
  card=features(w['text']);rendered=[''.join(ALPH[v]for v in row)for row in w['text']];texts.append(dict(key=w['key'],text=rendered,readability_v3=card));print('EYE LEGAL TEXT',m,w['key'],'\n'+'\n'.join(rendered),flush=True)
 result=dict(machine=m,verdict='UNKNOWN'if obj['legal_keys']is None else'EYE_EMPTY'if not obj['legal_keys']else'LEGAL_TEXT',legal_keys=obj['legal_keys'],nominal_domain=DOMAINS[m],eye_seconds=call['seconds'],call=call,emitted=texts,nulls=pin(seal));write(R/f'{m}_EYE1075.json',result);write(R/f'{m}_EYE_ACCESS1075.json',dict(status='COMPLETE',runs=1,**access));checkpoint(f'{m} sole exhaustive Eye census {result["verdict"]} keys{obj["legal_keys"]}');return result

def main(stage):
 clock('stage_start',stage_number=stage);ms={1:STAGE1,2:STAGE2,3:STAGE3}[stage];status=read(R/'STATUS1075.json')['machines']if(R/'STATUS1075.json').exists()else[]
 for m in ms:
  if any(s['machine']==m for s in status):continue
  elapsed=clock('before_machine',machine=m,stage_number=stage)
  if elapsed>={1:5400,2:8400,3:10800}[stage]:
   status.append(dict(machine=m,verdict='INCOMPLETE_TIME_LIMIT',reason='Frozen stage deadline exhausted before starting this machine'));write(R/'STATUS1075.json',dict(machines=status));continue
  try:
   if stage==3:
    from ec1075_qualify import qualify_nominal
    q=qualify_nominal(m)
    if not q['passed']:status.append(dict(machine=m,verdict='CONTROL_FAIL',reason=q));continue
    if q['price'].get('status')=='UNKNOWN_PRICE_CAP' or q['price']['seconds']>=1800:status.append(dict(machine=m,verdict='REQUEST_DRAFT_READY',reason='Synthetic full-domain pricing capped or>=30minutes',price=q['price']));continue
   pilot=None
   if stage==2:
    pilot=cohort(m,'pilot')
    if not pilot['passed']:status.append(dict(machine=m,verdict='PILOT_FAIL',pilot=pilot['successes']));continue
   gate=cohort(m,'gate')
   if not gate['passed']:status.append(dict(machine=m,verdict='GATE_FAIL',gate=gate['successes'],pilot=pilot['successes']if pilot else None));continue
   r=eye(m);status.append(dict(machine=m,gate=gate['successes'],pilot=pilot['successes']if pilot else None,**{k:r.get(k)for k in ['verdict','legal_keys','eye_seconds']}))
  except Exception as e:
   status.append(dict(machine=m,verdict='INCOMPLETE',reason=repr(e)));write(R/f'{m}_EXCEPTION1075.json',dict(error=repr(e),utc=dt.datetime.now(dt.timezone.utc).isoformat()));print('EXCEPTION',m,repr(e),flush=True)
  finally:write(R/'STATUS1075.json',dict(machines=status));checkpoint(f'{m} stage{stage} outcome checkpoint')
 clock('stage_complete',stage_number=stage);checkpoint(f'stage{stage} complete')
if __name__=='__main__':main(int(sys.argv[1]))
