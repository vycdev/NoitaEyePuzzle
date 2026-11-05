"""Fresh sealed prose cohorts and gated affine/free naming puzzle runs."""
from fm1077_solver import *
_tree=ast.parse((ROOT/'scripts/rt1065_controls.py').read_text());_nodes=[n for n in _tree.body if isinstance(n,ast.FunctionDef)and n.name in ['opening','lcp','plaintext']or isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='COPIES'for t in n.targets)];exec(compile(ast.Module(body=_nodes,type_ignores=[]),'pinned1075_source1077','exec'),globals())
ORDER=['RAILRING','SD_TRIT','AQ82','AT82','ABIT82','AQ41','FOLDMOB','RAILPAIR','WALL9','WALL81','WALL82','FOLDA81','DTRI','S3C7C41']
def settings():return read(R/'FREEZE1077.json')
def seed(m,mode,stage):return read(R/'AFFINE_PRODUCTION_FREEZE1077.json')[stage+'_seeds'][m]if mode=='affine'else settings()[stage+'_seeds'][m]
def opening_ok(text):return list(map(len,text))==L and all(lcp(text[i],text[j])==opening(i,j)for i,j in itertools.combinations(range(9),2))
def fetch(bid):
 p=G/f'books/pg{bid}.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
 if not p.exists():
  with urllib.request.urlopen(url,timeout=30)as f:p.write_bytes(f.read())
 raw=p.read_bytes();s=raw.decode('utf-8-sig');title=re.search(r'^Title:\s*(.+)',s,re.M);language=re.search(r'^Language:\s*(.+)',s,re.M);start=re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*\n',s);end=re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK',s);assert start and end
 body=unicodedata.normalize('NFKD',s[start.end():end.start()].lower()).encode('ascii','ignore').decode();norm=re.sub('[^a-z]+',' ',body).strip();assert len(norm)>25000,'Source too short';np=G/f'books/A27_{bid}.txt';np.write_text(norm)
 ratio=sum(len(z)>55 for z in body.splitlines())/max(1,sum(bool(z.strip())for z in body.splitlines()))
 return dict(book=bid,title=title[1].strip()if title else None,language=language[1].strip()if language else None,url=url,raw=pin(p),normalized=pin(np),collapsed_sha256=hashlib.sha256(norm.replace(' ','').encode()).hexdigest(),normalized_newline_sha256=hashlib.sha256((norm+'\n').encode()).hexdigest(),characters=len(norm),long_line_fraction=ratio)
def sources(m,mode,stage):
 path=R/f'{m}_{mode}_{stage}_SOURCE1077.json'
 if path.exists():return read(path)['books']
 candidates=[r['book']for r in read(R/'RESERVATIONS1077.json')['books']if r['machine']==m and r['mode']==mode and r['role']==stage+'_candidate'];foreign=read(G/'foreign_union1077.json');old=set(foreign['hashes']);used=set(foreign['ids']);selected=[];rejected=[]
 for bid in candidates:
  assert bid not in used
  try:
   row=fetch(bid);assert row['language']=='English','Not English';assert row['long_line_fraction']>=.45,'Insufficient prose formatting';hs={row['raw']['sha256'],row['normalized']['sha256'],row['collapsed_sha256'],row['normalized_newline_sha256']};assert not hs&old,'Prior hash collision';selected.append(row);print('source',m,mode,stage,bid,row['title'],flush=True)
   if len(selected)==4:break
  except Exception as e:rejected.append(dict(book=bid,error=repr(e)));print('source skip',bid,str(e),flush=True)
 write(path,dict(machine=m,mode=mode,cohort=stage,before_plants=True,books=selected,used_ids=[r['book']for r in selected],rejected=rejected,required=4,hashes_disjoint=True));assert len(selected)==4,'Source pool exhausted before any cohort plant';return selected

def prepare(m,mode,stage):
 clock('prepare',machine=m,mode=mode,cohort=stage);path=R/f'{m}_{mode}_{stage}_INPUT_SEAL1077.json'
 if path.exists():return read(path)['cases']
 pushed(R/'FREEZE1077.json');pushed(R/'IMPLEMENTATION1077.json')
 if mode=='affine':pushed(R/'AFFINE_PRODUCTION_FREEZE1077.json')
 if m=='FOLDMOB'and mode=='affine':
  fp=R/('FOLDMOB_AFFINE_CANON_IMPLEMENTATION1077.json'if(R/'FOLDMOB_AFFINE_CANON_IMPLEMENTATION1077.json').exists()else'FOLDMOB_AFFINE_IMPLEMENTATION1077.json');pushed(fp);assert sha(ROOT/read(fp)['binary']['path'])==read(fp)['binary']['sha256']
 if mode=='affine'and m in ['WALL81','FOLDA81']and(R/'RESET_PREFIX_IMPLEMENTATION1077.json').exists():
  fp=R/'RESET_PREFIX_IMPLEMENTATION1077.json';pushed(fp);assert sha(ROOT/read(fp)['binary']['path'])==read(fp)['binary']['sha256']
 books=sources(m,mode,stage);checkpoint(f'{m} {mode} {stage} source freeze before plants')
 cores=None
 if m in NA and m not in ['DTRI','S3C7C41']:cores=next(r for r in read(ROOT/'results/exact_census_1070_20261105/CONTROLS1070.json')['machines']if r['machine']==m)['lawful_core_keys']
 cases=[]
 for i,b in enumerate(books):
  ss=seed(m,mode,stage)+i;rng=random.Random(ss);text,windows=plaintext(ss,(ROOT/b['normalized']['path']).read_text());assert opening_ok(text);draws=None
  if m in ['DTRI','S3C7C41']:
   packet=str(len(text))+'\n'+'\n'.join(str(len(r))+' '+' '.join(map(str,r))for r in text)+'\n';p=subprocess.run([str(ROOT/'generated/ec1075/ec1075_draw'),m,str(ss+2000)],input=packet,text=True,capture_output=True,timeout=120,check=True);draw=json.loads(p.stdout);draws=draw['draws'];assert draw['key']is not None,'Frozen actual-no-doubles key conditioning budget exhausted';key=draw['key']
  else:key=rng.choice(cores)+rng.randrange(83)if cores else rng.randrange(DOMAINS[m])
  if mode=='free':sig=list(range(83));random.Random(ss+3000).shuffle(sig);aff=None
  else:aff=[rng.randrange(1,83),rng.randrange(83)];sig=[(aff[0]*y+aff[1])%83 for y in range(83)]
  cipher=physical(m,key,text,sig);pi=list(range(83));random.Random(ss+1000).shuffle(pi);null=[[pi[y]for y in r]for r in cipher]
  inp=G/f'{m}/{mode}/{stage}/plant{i}.json';ans=G/f'{m}/{mode}/{stage}/answer{i}.json';nul=G/f'{m}/{mode}/{stage}/null{i}.json';write(inp,dict(ciphertext=cipher));write(nul,dict(ciphertext=null));write(ans,dict(key=key,naming=sig,affine=aff,plaintext=text,book=b['book'],windows=windows,conditioning_draws=draws));cases.append(dict(i=i,seed=ss,book=b['book'],plant=pin(inp),answer=pin(ans),null=pin(nul),null_permutation=pi,doubles=sum(a==b for r in cipher for a,b in zip(r,r[1:]))))
 write(path,dict(machine=m,mode=mode,cohort=stage,cases=cases,source=pin(R/f'{m}_{mode}_{stage}_SOURCE1077.json'),procedural_separation=True));checkpoint(f'{m} {mode} {stage} seal inputs before solving');return cases

def certify(m,obj,w,ans,ct,mode):
 total=sum(L);complete=obj['status']=='COMPLETE';truth=ans['plaintext'];true_w=[x for x in obj['witnesses']if x['text']==truth];correct=sum(a==b for r,s in zip(truth,w['text'])for a,b in zip(r,s))if w else 0
 selected_replay=bool(w)and physical(m,w['key'],w['text'],naming(w))==ct;planted_replay=physical(m,ans['key'],truth,ans['naming'])==ct
 residual=[dict(body=i,offset=j,truth=a,selected=b)for i,(r,s)in enumerate(zip(truth,w['text']))for j,(a,b)in enumerate(zip(r,s))if a!=b]if w else[]
 unique=len({json.dumps(x['text'])for x in obj['witnesses']})==1;certified=complete and bool(true_w)and selected_replay and planted_replay
 rank=None
 if complete:
  from fm1077_readability import model
  lp=model()['lp'];scores={tuple(map(tuple,x['text'])):math.fsum(float(lp[((a*27+b)*27+c)*27+d])for r in x['text']for a,b,c,d in zip(r,r[1:],r[2:],r[3:]))for x in obj['witnesses']};ts=scores.get(tuple(map(tuple,truth)));rank=1+sum(v>ts for v in scores.values())if ts is not None else None
 return dict(success=certified and correct>=.98*total and(not unique or correct==total),complete=complete,correct=correct,total=total,exact=correct==total,witnesses=len(obj['witnesses']),distinct_plaintexts=len({json.dumps(x['text'])for x in obj['witnesses']}),true_class_present=bool(true_w),true_class_rank=rank,selected_reencrypts=selected_replay,planted_reencrypts=planted_replay,residuals_certified=certified,residual_certificate=residual if certified else[],unique_plaintext=unique)

def cohort(m,mode,stage):
 cases=prepare(m,mode,stage);calls=[]
 for row in cases:
  ct=read(ROOT/row['plant']['path'])['ciphertext'];obj,call=solve(m,ct,f'{m}_{mode}_{stage}_plant{row["i"]}',mode=mode,cap=30 if mode=='free'else 120);w,s=select(obj);sp=G/'outputs'/f'{m}_{mode}_{stage}_select{row["i"]}.json';write(sp,dict(selected=w,score=s));calls.append(dict(i=row['i'],kind='plant',call=call,selection=pin(sp)))
  if mode=='free':
   # Exact group action transports every complete class; prefixes remain lower
   # bounds if parent search capped. No additional numerical solver call.
   pi=row['null_permutation'];nul={**obj,'witnesses':[{**x,'naming':[pi[y]for y in naming(x)]}for x in obj['witnesses']]};np=G/'outputs'/f'{m}_{mode}_{stage}_null{row["i"]}.json';write(np,nul);nc=dict(status=nul['status'],witnesses=len(nul['witnesses']),output=pin(np),seconds=0,derived_bijection=True,proof='sigma_new=pi composed sigma; all plaintext classes preserved. Complete iff parent complete; otherwise nonempty lower bound only.')
  else:nul,nc=solve(m,read(ROOT/row['null']['path'])['ciphertext'],f'{m}_{mode}_{stage}_null{row["i"]}',mode=mode)
  nw,ns=select(nul);nsp=G/'outputs'/f'{m}_{mode}_{stage}_null_select{row["i"]}.json';write(nsp,dict(selected=nw,score=ns));calls.append(dict(i=row['i'],kind='null',call=nc,selection=pin(nsp)))
 seal=R/f'{m}_{mode}_{stage}_OUTPUT_SEAL1077.json';write(seal,dict(machine=m,mode=mode,cohort=stage,calls=calls,all_outputs_and_selections_before_answers=True));checkpoint(f'{m} {mode} {stage} outputs sealed before answer reveal');pushed(seal)
 clock('reveal',machine=m,mode=mode,cohort=stage);rows=[]
 for row in cases:
  pc=next(c for c in calls if c['i']==row['i']and c['kind']=='plant');nc=next(c for c in calls if c['i']==row['i']and c['kind']=='null');obj=read(ROOT/pc['call']['output']['path']);nul=read(ROOT/nc['call']['output']['path']);ans=read(ROOT/row['answer']['path']);ct=read(ROOT/row['plant']['path'])['ciphertext'];w=read(ROOT/pc['selection']['path'])['selected'];r=certify(m,obj,w,ans,ct,mode);r.update(i=row['i'],book=row['book'],null_witnesses=len(nul['witnesses']),null_silent=nul['status']=='COMPLETE'and not nul['witnesses'],seconds=pc['call']['seconds'])
  if mode=='free':
   nsig=[row['null_permutation'][y]for y in ans['naming']];nullct=read(ROOT/row['null']['path'])['ciphertext'];assert physical(m,ans['key'],ans['plaintext'],nsig)==nullct;r.update(null_contains_planted_prose=True,null_constructive_certificate=dict(key=ans['key'],naming=nsig,all9_reencrypt_exact=True,plaintext_sha256=hashlib.sha256(json.dumps(ans['plaintext']).encode()).hexdigest()),null_silent=False)
  rows.append(r)
 successes=sum(r['success']for r in rows);nulls=sum(not r['null_silent']for r in rows);result=dict(machine=m,mode=mode,cohort=stage,passed=successes>=3 and nulls==0,successes=successes,null_nonsilent_or_unresolved=nulls,rows=rows,input_seal=pin(R/f'{m}_{mode}_{stage}_INPUT_SEAL1077.json'),output_seal=pin(seal));write(R/f'{m}_{mode}_{stage}_GRADE1077.json',result);checkpoint(f'{m} {mode} {stage} recovery{successes}of4 null failures{nulls}');return result

def main(mode):
 clock('campaign_start',mode=mode);statuspath=R/f'STATUS_{mode}1077.json';status=read(statuspath)['machines']if statuspath.exists()else[]
 for m in ORDER:
  if any(x['machine']==m for x in status):continue
  elapsed=clock('before_machine',machine=m,mode=mode)
  if elapsed>=(8100 if mode=='free'else 10500):status.append(dict(machine=m,verdict='INCOMPLETE_TIME_LIMIT',reason='Frozen stage time limit reached'));write(statuspath,dict(machines=status));continue
  try:
   pilot=cohort(m,mode,'pilot');entry=dict(machine=m,pilot=pilot['successes'],nulls=pilot['null_nonsilent_or_unresolved'],witnesses=[r['witnesses']for r in pilot['rows']],verdict='FN_WALL'if not pilot['passed']else'PILOT_PASS')
   if pilot['passed']:
    gate=cohort(m,mode,'gate');entry.update(gate=gate['successes'],gate_nulls=gate['null_nonsilent_or_unresolved'],verdict='GATE_PASS'if gate['passed']else'GATE_FAIL')
    if gate['passed']:
     from fm1077_eye import eye
     entry.update(eye(m,mode))
   status.append(entry)
  except Exception as e:status.append(dict(machine=m,verdict='INCOMPLETE',reason=repr(e)));write(R/f'{m}_{mode}_EXCEPTION1077.json',dict(error=repr(e)));print('EXCEPTION',m,mode,repr(e),flush=True)
  write(statuspath,dict(machines=status));checkpoint(f'{m} {mode} outcome checkpoint')
 clock('campaign_complete',mode=mode);checkpoint(f'{mode} campaign stage complete')
if __name__=='__main__':main(sys.argv[1])
