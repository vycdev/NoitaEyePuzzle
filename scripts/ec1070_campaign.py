"""Sealed public-prose controls and one frozen Eye census per admitted recipe."""
from ec1070_run import *
# Copy the exact independent1065 synthetic geometry without importing its I/O.
_tree=ast.parse((ROOT/'scripts/rt1065_controls.py').read_text())
_nodes=[n for n in _tree.body if isinstance(n,ast.FunctionDef)and n.name in ['opening','lcp','plaintext'] or isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='COPIES'for t in n.targets)]
exec(compile(ast.Module(body=_nodes,type_ignores=[]),'pinned1065_synthetic_geometry1070','exec'),globals())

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

def sources(m,stage):
 records=read(R/'RESERVATIONS1070.json')['books'];candidates=[r['book']for r in records if r['machine']==m and r['role']==stage+'_candidate'];prior=read(G/'foreign_union1070.json');old=set(prior['hashes']);used=set(prior['ids']);selected=[];rejected=[]
 for bid in candidates:
  assert bid not in used
  try:
   row=fetch(bid);hs={row['raw']['sha256'],row['normalized']['sha256'],row['collapsed_sha256'],row['normalized_newline_sha256']};assert not hs&old,'Prior source hash collision';assert row['language']=='English','Not English';assert row['long_line_fraction']>=.45,'Insufficient prose formatting'
   selected.append(row);print('source',m,stage,bid,row['title'],flush=True)
   if len(selected)==4:break
  except Exception as e:rejected.append(dict(book=bid,error=repr(e)));print('source skip',bid,str(e),flush=True)
 write(R/f'{m}_{stage.upper()}_SOURCE_FREEZE1070.json',dict(before_plants=True,books=selected,rejected=rejected,required=4,hashes_disjoint=True,source_law='Verbatim normalized public-domain prose windows joined under frozen1065 opening and shifted34-character copy geometry. No Eye49-cell mask conditioning, no key/source redraw after plant creation.',candidate_preflight='English header,25000characters and>=.45 nonempty lines longer than55characters; deterministic reservation order, no plant/output used for source selection.',seed_base=next(r[stage+'_seed_base']for r in read(R/'FREEZE1070.json')['models']if r['machine']==m)))
 assert len(selected)==4,f'Only {len(selected)} usable prose books in reserved{stage}pool'
 return selected

def prepare(m,stage):
 clock('stage2_prepare',machine=m,cohort=stage);sf=R/f'{m}_{stage.upper()}_INPUT_SEAL1070.json';assert not sf.exists(),'No cohort redraw'
 pushed(R/'FREEZE1070.json');pushed(R/'ENGINE_FREEZE1070.json');pushed(R/'FRESHNESS_DELTA1070.json')
 book_rows=sources(m,stage);sources_path=R/f'{m}_{stage.upper()}_SOURCE_FREEZE1070.json';checkpoint(f'{m} {stage} source freeze before fresh plants')
 base=next(r[stage+'_seed_base']for r in read(R/'FREEZE1070.json')['models']if r['machine']==m)
 control=next(r for r in read(R/'CONTROLS1070.json')['machines']if r['machine']==m);cores=control['lawful_core_keys'];cases=[]
 for i,b in enumerate(book_rows):
  seed=base+i;rng=random.Random(seed);key=rng.choice(cores)+rng.randrange(83)if m in NA else rng.randrange(DOMAINS[m]);text,windows=plaintext(seed,(ROOT/b['normalized']['path']).read_text());cipher=physical(m,key,text)
  pi=list(range(83));random.Random(seed+1000).shuffle(pi);null=[[pi[y]for y in row]for row in cipher]
  inp=G/f'{m}/{stage}/plant_{i}.json';ans=G/f'{m}/{stage}/answer_{i}.json';nul=G/f'{m}/{stage}/null_{i}.json'
  write(inp,dict(ciphertext=cipher));write(ans,dict(key=key,plaintext=text,book=b['book'],windows=windows));write(nul,dict(ciphertext=null))
  cases.append(dict(i=i,seed=seed,book=b['book'],plant=pin(inp),answer=pin(ans),null=pin(nul),null_seed=seed+1000,doubles=sum(a==b for row in cipher for a,b in zip(row,row[1:])),geometry=dict(lengths=L,characters=sum(L),opening_forks=36,copied_spans=len(COPIES))))
 write(sf,dict(machine=m,cohort=stage,cases=cases,source_freeze=pin(sources_path),engine=pin(G/'ec1070_engine'),blinding='Same-executor procedural separation; solver gets ciphertext only. All8outputs sealed and pushed before answers reopen; no independent-human or OS-enforced blindness claimed.'))
 checkpoint(f'{m} seal fresh {stage} inputs before solving')
 return cases

def cohort(m,stage):
 cases=prepare(m,stage);clock('stage2_solve',machine=m,cohort=stage);calls=[]
 for row in cases:
  for kind in ['plant','null']:
   cipher=read(ROOT/row[kind]['path'])['ciphertext']
   try:
    if clock('stage2_before_call',machine=m,cohort=stage,kind=kind,i=row['i'])>11700:raise subprocess.TimeoutExpired('remaining-time-reserve',120)
    obj,call=solve(m,cipher,f'{m}_{stage}_{kind}_{row["i"]}')
   except subprocess.TimeoutExpired:
    obj=dict(status='UNKNOWN_TIME_CAP',legal_keys=None,text=[],witnesses=[]);out=G/'outputs'/f'{m}_{stage}_{kind}_{row["i"]}_CAP.json';write(out,obj);call=dict(output=pin(out),seconds=120,status='UNKNOWN_TIME_CAP',machine=m,label=f'{m}_{stage}_{kind}_{row["i"]}')
   calls.append(dict(i=row['i'],kind=kind,call=call));print('cohort',m,stage,kind,row['i'],obj['legal_keys'],round(call['seconds'],3),flush=True)
 outseal=R/f'{m}_{stage.upper()}_OUTPUT_SEAL1070.json';write(outseal,dict(machine=m,cohort=stage,calls=calls,all_outputs_sealed_before_answers=True,utc=dt.datetime.now(dt.timezone.utc).isoformat()));checkpoint(f'{m} push sealed {stage} outputs before answer reveal')
 pushed(outseal);clock('stage2_reveal',machine=m,cohort=stage);evals=[]
 for row in cases:
  ans=read(ROOT/row['answer']['path']);cts={r['kind']:r['call']for r in calls if r['i']==row['i']};obj=read(ROOT/cts['plant']['output']['path']);nul=read(ROOT/cts['null']['output']['path']);cipher=read(ROOT/row['plant']['path'])['ciphertext'];exact=obj['text']==ans['plaintext'];replay=bool(obj['legal_keys'])and physical(m,obj['first_key'],obj['text'])==cipher;assert physical(m,ans['key'],ans['plaintext'])==cipher
  evals.append(dict(i=row['i'],book=row['book'],exact=exact,correct=sum(a==b for x,y in zip(obj['text'],ans['plaintext'])for a,b in zip(x,y)),total=sum(L),reencrypts_all9=replay,legal_keys=obj['legal_keys'],planted_key=ans['key'],selected_key=obj.get('first_key'),null_legal_keys=nul['legal_keys'],capped=obj['legal_keys']is None or nul['legal_keys']is None))
 passed=all(r['exact']and r['reencrypts_all9']and r['null_legal_keys']==0 for r in evals);cap=any(r['capped']for r in evals)
 result=dict(machine=m,cohort=stage,passed=passed,exact_successes=sum(r['exact']for r in evals),null_emissions=sum(bool(r['null_legal_keys'])for r in evals),capped=cap,rows=evals,input_seal=pin(R/f'{m}_{stage.upper()}_INPUT_SEAL1070.json'),output_seal=pin(outseal));write(R/f'{m}_{stage.upper()}1070.json',result);checkpoint(f'{m} {stage} exact{result["exact_successes"]}of4 null-emitting cases{result["null_emissions"]}');return result

def load_eye(m):
 # This function is reached only after this particular machine's gate is pushed.
 assert not (R/f'{m}_EYE_ACCESS1070.json').exists(),'One Eye packet stage per machine'
 pushed(R/f'{m}_GATE1070.json');assert read(R/f'{m}_GATE1070.json')['passed']
 write(R/f'{m}_EYE_ACCESS1070.json',dict(status='STARTED',runs=0,utc=dt.datetime.now(dt.timezone.utc).isoformat(),gate=pin(R/f'{m}_GATE1070.json')))
 # Exact paths only; no recursive discovery or historical answer access.
 candidates=['results/redteam_invariant_1065_20261105/generated/packet1065.json','results/eye_framing_redteam_959_20261103/generated/EYE_INPUT.json']
 for root in [ROOT,ROOT.with_name('NoitaEyePuzzle')]:
  for rel in candidates:
   p=root/rel
   if p.exists():
    raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()==PACKET_SHA;return json.loads(raw)['ciphertext'],dict(source_path=str(p),packet_sha256=PACKET_SHA,source='authenticated canonical cache')
 raw=(ROOT/'data/derived/messages.json').read_bytes();assert hashlib.sha256(raw).hexdigest()=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08';source=json.loads(raw)['messages'];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];cipher=[source[n]['values'][1:]for n in names];blob=(json.dumps(dict(ciphertext=cipher),sort_keys=True,indent=2)+'\n').encode();assert hashlib.sha256(blob).hexdigest()==PACKET_SHA;return cipher,dict(source='authenticated public raw framing fallback',packet_sha256=PACKET_SHA)

def eye(m):
 clock('stage2_eye_nulls',machine=m);pushed(R/f'{m}_GATE1070.json');assert read(R/f'{m}_GATE1070.json')['passed'];assert sha(G/'ec1070_engine')==read(R/'ENGINE_FREEZE1070.json')['engine']['sha256']
 write(R/f'{m}_EYE_FREEZE1070.json',dict(machine=m,domain=DOMAINS[m],engine=pin(G/'ec1070_engine'),gate=pin(R/f'{m}_GATE1070.json'),packet_sha256=PACKET_SHA,runs=1,nulls_first=True,cap_seconds=120,selector='lexicographically first legal key, no scoring',emission_and_reset='Unchanged frozen1058/1061 recipes.'))
 checkpoint(f'{m} push passing gate and one-call Eye freeze')
 cipher,access=load_eye(m);assert list(map(len,cipher))==L
 base=next(r['eye_null_seed_base']for r in read(R/'FREEZE1070.json')['models']if r['machine']==m);nulls=[]
 for i in range(4):
  pi=list(range(83));random.Random(base+i).shuffle(pi);child=[[pi[y]for y in row]for row in cipher];obj,call=solve(m,child,f'{m}_eye_null_{i}');nulls.append(dict(i=i,seed=base+i,common_permutation=pi,changed_cells=sum(x!=y for a,b in zip(cipher,child)for x,y in zip(a,b)),legal_keys=obj['legal_keys'],call=call))
 seal=R/f'{m}_EYE_NULL_SEAL1070.json';write(seal,dict(machine=m,nulls=nulls,outputs_sealed_before_parent=True,all_nulls_empty=all(r['legal_keys']==0 for r in nulls),utc=dt.datetime.now(dt.timezone.utc).isoformat()));checkpoint(f'{m} push four sealed Eye-parent isomorph null outputs')
 pushed(seal);assert all(r['legal_keys']==0 for r in nulls),'Eye-parent null legal emission: parent is not authorized'
 clock('stage2_single_eye_call',machine=m);obj,call=solve(m,cipher,f'{m}_eye_parent');texts=[]
 for w in obj['witnesses']:
  assert physical(m,w['key'],w['text'])==cipher
  from ec1070_readability import features
  card=features(w['text']);rendered=[''.join(ALPH[v]for v in row)for row in w['text']];texts.append(dict(key=w['key'],text=rendered,readability_v3=card));print('EYE LEGAL TEXT',m,w['key'],'\n'+'\n'.join(rendered),flush=True)
 result=dict(machine=m,verdict='EYE_EMPTY'if not obj['legal_keys']else'LEGAL_TEXT',nominal_keys_counted=DOMAINS[m],admissible_keys_counted=obj['admissible_keys'],legal_keys=obj['legal_keys'],wall_seconds=call['seconds'],call=call,emitted=texts,nulls=pin(seal),scope='Exact frozen finite recipe, independent of copy-premise screens; no group-wide or alternate-labelling exclusion.')
 write(R/f'{m}_EYE1070.json',result);write(R/f'{m}_EYE_ACCESS1070.json',dict(status='COMPLETE',runs=1,utc=dt.datetime.now(dt.timezone.utc).isoformat(),**access))
 if texts:
  alert=ROOT/'notes/pending/ALERT_DRAFT_1070.md';alert.write_text('Step1070 legal Eye text for '+m+'\n\n'+'\n\n'.join('Key '+str(t['key'])+'\n\n'+'\n'.join(t['text'])for t in texts)+'\n\nFrozen v3 verdicts are in the Eye receipt. No external alert sent.\n')
 checkpoint(f'{m} single full-domain Eye census {result["verdict"]} legal{obj["legal_keys"]}')
 return result

def main():
 clock('stage2_start');pushed(R/'ENGINE_FREEZE1070.json');pushed(R/'FRESHNESS_DELTA1070.json');results=[];controls=read(R/'CONTROLS1070.json')['machines']
 for m in read(R/'PRICE1070.json')['order']:
  ctrl=next(r for r in controls if r['machine']==m)
  if ctrl['status']!='CONTROL_PASS':results.append(dict(machine=m,verdict='CONTROL_FAIL',reason=ctrl['reason'],gate_score=None));continue
  elapsed=clock('stage2_before_machine',machine=m)
  if elapsed>=10800 or elapsed+max(900,ctrl['price']['seconds']*21*1.8+240)>11700:results.append(dict(machine=m,verdict='DEFERRED',reason='No new machine after180-minute start cutoff',gate_score=None));continue
  try:
   pilot=cohort(m,'pilot')
   if not pilot['passed']:results.append(dict(machine=m,verdict='DEFERRED'if pilot['capped']else'PILOT_FAIL',gate_score=None,pilot_score=pilot['exact_successes'],reason='UNKNOWN cap'if pilot['capped']else'Exact/null rule failed'));continue
   gate=cohort(m,'gate')
   if not gate['passed']:results.append(dict(machine=m,verdict='DEFERRED'if gate['capped']else'GATE_FAIL',gate_score=gate['exact_successes'],pilot_score=4,reason='UNKNOWN cap'if gate['capped']else'Exact/null rule failed'));continue
   actual=eye(m);results.append(dict(machine=m,verdict=actual['verdict'],gate_score=4,pilot_score=4,eye_wall_seconds=actual['wall_seconds'],keys_counted=actual['nominal_keys_counted'],admissible_keys=actual['admissible_keys_counted'],legal_keys=actual['legal_keys']))
  except Exception as e:
   results.append(dict(machine=m,verdict='DEFERRED',reason=repr(e),gate_score=read(R/f'{m}_GATE1070.json')['exact_successes']if(R/f'{m}_GATE1070.json').exists()else None));write(R/f'{m}_EXCEPTION1070.json',dict(machine=m,error=repr(e),utc=dt.datetime.now(dt.timezone.utc).isoformat()));print('MACHINE BLOCKED',m,repr(e),flush=True)
  finally:write(R/'STATUS1070.json',dict(machines=results,workers=1))
 write(R/'STATUS1070.json',dict(machines=results,workers=1));clock('stage2_complete');checkpoint('checkpoint all reached machine verdicts and consumed Eye authorizations')
if __name__=='__main__':main()
