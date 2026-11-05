"""Literal forward recount and synthetic seed replay; launches no Eye search."""
from m86_1084_common import *
from functools import lru_cache
@lru_cache(None)
def literal_ports(m,n,A):
 rows=[]
 for x in range(n):
  if m=='CYL7':rows.append([(x+(j+1)*pow(1+(x//7)%A,-1,n))%n for j in range(A)]);continue
  scored=[]
  for y in range(n):
   if x==y:continue
   delta=(y-x)%n
   if m=='CARILLON':z=(delta*delta+(x//9+1)*delta+3*(x%9)*(delta%3))%n
   elif m=='ANNEAL':z=((delta^(2*x))*(delta^(x//2))+7*y)%n
   elif m=='RETE':z=(y*y+x*y+3*delta)%n
   elif m=='VAULT':z=(delta*(1+x%9)+5*(y//9)*(y//9)+3*(y%9)*(y%9))%n
   else:raise ValueError(m)
   scored.append((0 if delta==1 else 1,z if delta!=1 else 0,delta,y))
  rows.append([v[3]for v in sorted(scored)[:A]])
 return rows
def forward(m,q,pt,names,n=83,A=27):
 ports=literal_ports(m,n,A);ct=[]
 for text in pt:
  state=q;row=[]
  for a in text:state=ports[state][a];row.append(names[state])
  ct.append(row)
 return ct
def parse_graph(call):
 it=iter(map(int,(ROOT/call['input']['path']).read_text().split()));n=call['n'];A=call['A'];T=[[next(it)for _ in range(A)]for _ in range(n)];ct=[[next(it)for _ in range(next(it))]for _ in range(next(it))];assert T==literal_ports(call['model'],n,A);return ct
def conflicts(m,pt,child):
 T=literal_ports(m,83,27);out=[]
 for q in range(83):
  f={};iv={};bad=None
  for bi,(row,cy)in enumerate(zip(pt,child)):
   state=q
   for ti,(a,y)in enumerate(zip(row,cy)):
    state=T[state][a]
    if state in f and f[state]!=y:bad=dict(q=q,body=bi,offset=ti,physical=state,glyph=y,conflicting_glyph=f[state],kind='function');break
    if y in iv and iv[y]!=state:bad=dict(q=q,body=bi,offset=ti,physical=state,glyph=y,conflicting_state=iv[y],kind='injectivity');break
    f[state]=y;iv[y]=state
   if bad:break
  if bad is None:return None
  out.append(bad)
 return out
def seal_order(inputpath,outputpath,gradepath):
 commits=[]
 for p in [inputpath,outputpath,gradepath]:
  v=subprocess.check_output(['git','log','--diff-filter=A','--format=%H','--',str(p.relative_to(ROOT))],text=True).splitlines();assert v;commits.append(v[-1])
 assert len(set(commits))==3
 for a,b in zip(commits,commits[1:]):assert subprocess.run(['git','merge-base','--is-ancestor',a,b]).returncode==0
 return commits
def graph_recount():
 import numpy as np
 table=np.memmap(ROOT/read(OLD/'SELECTOR1076.json')['table']['path'],dtype='<f8',mode='r')
 def scalar(w):
  value=0.0
  for row in w['text']:
   for i in range(len(row)):
    k=min(i+1,5);index=0
    for a in row[i-k+1:i+1]:index=index*27+a
    value+=float(table[sum(27**j for j in range(1,k))+index])
  return value
 calls=[json.loads(l)for l in(G/'calls1084.jsonl').read_text().splitlines()];assert len(calls)==len({c['label']for c in calls});counts=collections.Counter();witnesses=characters=0;cache={}
 for c in calls:
  for key in ['output','binary']:
   p=c[key];path=p['path']
   if path not in cache:cache[path]=sha(ROOT/path)
   assert cache[path]==p['sha256']
  o=read(ROOT/c['output']['path']);assert o['status']==c['status']and len(o['witnesses'])==c['witnesses'];counts[o['status']]+=1
  # Empty Eye inputs need not be opened again. Their single-run output seal is checked.
  if not o['witnesses']and('eye_'in c['label'].lower()or'historical_'in c['label']):continue
  assert sha(ROOT/c['input']['path'])==c['input']['sha256'];ct=parse_graph(c)
  for w in o['witnesses']:
   assert sorted(w['naming'])==list(range(c['n']));assert 0<=w['key']<c['n'];assert forward(c['model'],w['key'],w['text'],w['naming'],c['n'],c['A'])==ct;witnesses+=1;characters+=sum(map(len,ct))
 controls=read(R/'CONTROLS1084.json')
 for r in controls['full']:
  a=read(ROOT/r['artifact']['path']);assert forward(a['model'],a['key'],a['text'],a['naming'])==a['ciphertext'];witnesses+=1;characters+=1027
 rows=[];certificates=residuals=0
 for p in sorted(R.glob('*_GRADE1084.json')):
  if p.name.startswith('FILLER_'):continue
  gr=read(p);m=gr['model'];phase=gr['phase'];inp=R/f'{m}_{phase}_INPUT_SEAL1084.json';outp=R/f'{m}_{phase}_OUTPUT_SEAL1084.json';assert pin(inp)==gr['input_seal']and pin(outp)==gr['output_seal'];ins=read(inp);outs=read(outp)['calls'];passes=0
  for e,old in zip(ins['cases'],gr['rows']):
   assert all(sha(ROOT/e[k]['path'])==e[k]['sha256']for k in ['plant','answer','null','certificate'])
   ans=read(ROOT/e['answer']['path']);ct=read(ROOT/e['plant']['path'])['ciphertext'];pc=next(z for z in outs if z['i']==e['i']and z['kind']=='plant');nc=next(z for z in outs if z['i']==e['i']and z['kind']=='null');o=read(ROOT/pc['call']['output']['path']);no=read(ROOT/nc['call']['output']['path']);selected=read(ROOT/pc['selection']['path'])['selected'];ws=o['witnesses'];expected=min(ws,key=lambda w:(-scalar(w),w['text'],w['key'],w['naming']))if ws and o['status']=='COMPLETE'else None;assert expected==selected
   if selected:assert read(ROOT/pc['selection']['path'])['score']==scalar(selected)
   truth=ans['plaintext'];assert forward(m,ans['key'],truth,ans['naming'])==ct;witnesses+=1;characters+=1027;texts={tuple(map(tuple,w['text']))for w in ws};true=tuple(map(tuple,truth))in texts;cor=sum(a==b for r,s in zip(truth,selected['text'])for a,b in zip(r,s))if selected else 0;sr=bool(selected)and forward(m,selected['key'],selected['text'],selected['naming'])==ct;cert=o['status']=='COMPLETE'and true and sr;success=cert and cor>=1007 and(len(texts)!=1 or cor==1027)and e['facts']['pass'];rank=1+sum(scalar(w)>scalar(dict(text=truth))for w in ws)if o['status']=='COMPLETE'and true else None;diff=[dict(body=i,offset=j,truth=a,selected=b)for i,(r,s)in enumerate(zip(truth,selected['text']))for j,(a,b)in enumerate(zip(r,s))if a!=b]if selected else[];assert old['success']==success and old['correct']==cor and old['true_class_rank']==rank;assert old['residuals']==(diff if cert else[]);residuals+=len(diff);assert old['null_silent']==(no['status']=='COMPLETE'and not no['witnesses']);passes+=success
   child=read(ROOT/e['null']['path'])['ciphertext'];nc=read(ROOT/e['certificate']['path']);assert nc['parent_plaintext_exclusion']==conflicts(m,truth,child)and len(nc['parent_plaintext_exclusion'])==83
   assert all(collections.Counter(a)==collections.Counter(b)for a,b in zip(ct,child));assert pattern(sum(ct,[]))!=pattern(sum(child,[]));assert all(ct[b][t]==child[b][t]for b,ts in enumerate(nc['fixed_positions'])for t in ts)
   assert all(pattern(child[h['i']][h['s']:h['t']])==pattern(child[h['j']][h['u']:h['v']])for h in nc['detected_blocks']);certificates+=1
  assert passes==gr['successes']and gr['passed']==(passes>=3 and all(z['null_silent']for z in gr['rows']));rows.append(dict(model=m,phase=phase,successes=passes,seal_ancestor_commits=seal_order(inp,outp,p)))
 eye=[]
 for p in sorted(R.glob('*_EYE_ACCESS1084.json')):
  if p.name.startswith('FILLER_'):continue
  z=read(p);assert z['parent_calls']in[0,1];m=p.name.split('_')[0];result=read(R/f'{m}_EYE1084.json');null_inputs=read(R/f'{m}_EYE_NULL_INPUT_SEAL1084.json')['nulls'];null_outputs=read(R/f'{m}_EYE_NULL_OUTPUT_SEAL1084.json')['calls'];assert len(null_inputs)==len(null_outputs)==4
  # This is a property audit of the already sealed parent, not a second census.
  parent=read(G/f'inputs/eye_{m}.json')['ciphertext']
  for ni,no in zip(null_inputs,null_outputs):
   child=read(ROOT/ni['input']['path'])['ciphertext'];cert=read(ROOT/ni['certificate']['path']);out=read(ROOT/no['call']['output']['path']);assert no['empty']and out['status']=='COMPLETE'and not out['witnesses'];assert all(collections.Counter(a)==collections.Counter(b)for a,b in zip(parent,child));assert pattern(sum(parent,[]))!=pattern(sum(child,[]));assert structural(child)['forks']==36 and structural(child)['mask49']and structural(child)['doubles']==0
   assert all(parent[b][t]==child[b][t]for b,ts in enumerate(cert['fixed_positions'])for t in ts);assert all(pattern(child[h['i']][h['s']:h['t']])==pattern(child[h['j']][h['u']:h['v']])for h in cert['detected_blocks']);assert len(cert['detected_blocks'])==18
  eye.append(dict(model=m,parent_calls=z['parent_calls'],verdict=result['verdict'],classes=result['classes'],null_certificates_rechecked=4))
 return dict(calls=len(calls),statuses=dict(counts),witnesses=witnesses,reencrypted_characters=characters,grades=rows,residual_coordinates=residuals,parent_null_certificates=certificates,reset_conflicts=83*certificates,eye=eye,controls_oracles=len(controls['reduced']),semantic_faults=controls['semantic_faults'])
def replay():
 from m86_1084_source import source_join
 from m86_1084_models import encode
 from m86_1084_nulls import make_null
 checks=[]
 for p in sorted(R.glob('*_INPUT_SEAL1084.json')):
  z=read(p)
  if 'cases'not in z:continue
  m=z['model'];phase=z['phase'];books=read(ROOT/z['sources']['path'])['books']
  for e,b in zip(z['cases'],books):
   ss=e['seed'];q=random.Random(ss).randrange(83);corpus=(ROOT/b['normalized']['path']).read_text();pt,prov=source_join(m,q,ss,corpus);sig=list(range(83));random.Random(ss+3000).shuffle(sig);ct=encode(m,q,pt,sig);child,cert=make_null(m,ct,ss+1000,truth=pt);ans=dict(key=q,naming=sig,plaintext=pt,book=b['book'],source_provenance=prov)
   artifacts=[('plant',dict(ciphertext=ct)),('answer',ans),('null',dict(ciphertext=child)),('certificate',cert)]
   for role,obj in artifacts:
    raw=(json.dumps(obj,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n').encode();assert hashlib.sha256(raw).hexdigest()==e[role]['sha256'],(m,phase,e['i'],role)
   checks.append(dict(model=m,phase=phase,case=e['i'],seed=ss,book=b['book'],artifacts=4,byte_identical=True))
 return checks
def filler_recount():
 from m86_1084_filler import context,FG
 ns=context();rows=[];calls=[];characters=witnesses=0
 if(FG/'calls.jsonl').exists():calls=[json.loads(l)for l in(FG/'calls.jsonl').read_text().splitlines()]
 import numpy as np
 lp=np.memmap(ROOT/'generated/fs1076/selector27.bin',dtype='<f8',mode='r');audit=dict(globals(),literal_decode=ns['literal_decode'],physical=ns['physical'],coreof=ns['coreof']);defs(ROOT/'scripts/bf1080_recount.py',{'scalar_score','literal'},audit)
 for c in calls:
  assert sha(ROOT/c['input']['path'])==c['input']['sha256']and sha(ROOT/c['binary']['path'])==c['binary']['sha256']
  assert sha(ROOT/c['output']['path'])==c['output']['sha256'];o=read(ROOT/c['output']['path']);assert o['status']==c['status'];assert len(o['classes'])==c['classes']
  if o['status']=='EMPTY':assert o['roots_complete']and not o['frontier_nodes']and not o['classes']
  if o['status']=='CERTIFIED_TOPK':assert o['roots_complete']and(o['frontier_nodes']==0 or o['frontier_upper']<o['cutoff'])
  if not o['classes']and('eye_'in c['label']or'historical'in c['label']):continue
  lines=(ROOT/c['input']['path']).read_text().splitlines();B=int(lines[0]);ct=[list(map(int,z.split()[1:]))for z in lines[1:B+1]];keys=[]
  for cl in o['classes']:
   pt=audit['literal'](c['model'],ct,cl['solution'],27,83,list(range(27)));assert pt==ns['plaintext'](cl);v=audit['scalar_score'](pt,lp,27,5);assert v==cl['log_likelihood'];keys.append((-v,cl['text'],cl['traversal_trace']));witnesses+=1;characters+=1027
  assert keys==sorted(keys)
 for p in sorted(R.glob('FILLER_*_GRADE1084.json')):
  gr=read(p);m=gr['model'];phase=gr['phase'];ip=R/f'FILLER_{m}_{phase}_INPUT_SEAL1084.json';op=R/f'FILLER_{m}_{phase}_OUTPUT_SEAL1084.json';passes=0
  for e,row in zip(read(ip)['entries'],gr['rows']):
   assert all(sha(ROOT/e[k]['path'])==e[k]['sha256']for k in ['input','answer','null','certificate'])
   eq=read(ROOT/row['equivalence']['path']);ans=eq['planted'];ct=read(ROOT/e['input']['path'])['ciphertext'];assert [[ans['naming'][y]for y in r]for r in ns['physical'](m,ans['key'],ans['plaintext'])]==ct;witnesses+=1;characters+=1027
   pt=eq['selected_plaintext'];cor=sum(a==b for r,s in zip(ans['plaintext'],pt)for a,b in zip(r,s))if pt else 0;assert cor==row['correct'];assert row['facts']==e['facts']and e['facts']['pass'];passed=row['status']=='CERTIFIED_TOPK'and cor>=1007 and row['null_empty']and row['parent_absent'];assert row['success']==passed;passes+=passed
   if pt:assert audit['literal'](m,ct,eq['selected']['solution'],27,83,list(range(27)))==pt
  assert gr['successes']==passes and gr['passed']==(passes>=3 and all(z['null_empty']and z['parent_absent']for z in gr['rows']));rows.append(dict(model=m,phase=phase,successes=passes,seal_ancestor_commits=seal_order(ip,op,p)))
 eyes=[]
 for p in sorted(R.glob('FILLER_*_EYE_ACCESS1084.json')):
  m=p.name.split('_')[1];access=read(p);assert access['parent_calls']in[0,1];nulls=read(R/f'FILLER_{m}_EYE_NULL_OUTPUT_SEAL1084.json')['rows'];assert len(nulls)==4 and all(z['call']['status']=='EMPTY'for z in nulls);assert all(read(ROOT/z['certificate']['path'])['all_original_isomorphs_preserved']for z in nulls)
  result=read(R/f'FILLER_{m}_EYE1084.json');lines=(ROOT/result['call']['input']['path']).read_text().splitlines();B=int(lines[0]);parent=[list(map(int,z.split()[1:]))for z in lines[1:B+1]];hits=ns['independent_detect'](parent);assert len(hits)==18
  for z in nulls:
   child=read(ROOT/z['input']['path'])['ciphertext'];assert all(collections.Counter(a)==collections.Counter(b)for a,b in zip(parent,child));assert pattern(sum(parent,[]))!=pattern(sum(child,[]));facts=structural(child);assert facts['forks']==36 and facts['mask49']and facts['doubles']==0;assert all(pattern(child[h['i']][h['s']:h['t']])==pattern(child[h['j']][h['u']:h['v']])for h in hits)
  eyes.append(dict(model=m,parent_calls=access['parent_calls'],nulls_empty=4,independent_isomorph_certificates=4))
 return dict(calls=len(calls),statuses=dict(collections.Counter(c['status']for c in calls)),witnesses=witnesses,reencrypted_characters=characters,grades=rows,eye=eyes)
def filler_replay():
 from m86_1084_filler import context,FG
 ns=context();rows=[]
 for p in sorted(R.glob('FILLER_*_INPUT_SEAL1084.json')):
  z=read(p)
  if 'entries'not in z:continue
  m=z['model'];phase=z['phase'];mi=['RANK7','FOLD11'].index(m);gate=phase=='gate'
  for e in z['entries']:
   i=e['i'];rng=random.Random(e['key_seed']);key=[rng.randrange(82),rng.randrange(82),rng.randrange(83)]
   for old in e['draws']:
    pt,rank,prov,facts=ns['builder'](m,key,e['book'],old['seed']);assert facts==old['facts'];assert facts['pass']==(old is e['draws'][-1])
   sig=list(range(83));random.Random(1084800000+10000*mi+1000*gate+i).shuffle(sig);ct=[[sig[y]for y in r]for r in rank];child,cert=ns['make_null'](ct,1084900000+10000*mi+1000*gate+i);assert read(ROOT/e['input']['path'])==dict(ciphertext=ct);assert read(ROOT/e['answer']['path'])==dict(key=key,naming=sig,plaintext=pt,source=prov);assert read(ROOT/e['null']['path'])==dict(ciphertext=child);oldcert=read(ROOT/e['certificate']['path']);assert all(oldcert[k]==v for k,v in cert.items());rows.append(dict(model=m,phase=phase,case=i,book=e['book'],fact_draws=len(e['draws']),artifacts=3,exact=True))
 return rows
def main():
 clock('stage5_recount_before');graph=graph_recount();fill=filler_recount()if(R/'FILLER_FREEZE1084.json').exists()else{};write(R/'RECOUNT1084.json',dict(status='PASS',graph=graph,filler=fill,scope='Independent explicit port ordering and literal list chart forward execution of every returned witness and planted answer. Scalar selectors, null conflicts, residuals, grades, seals and single-use Eye records checked. Sealed Eye packets used only to verify null invariants; no Eye solver rerun or new setting.'))
 clock('stage5_recount_complete',graph_witnesses=graph['witnesses'],graph_characters=graph['reencrypted_characters']);checks=replay();fchecks=filler_replay()if fill else[];write(R/'SEED_REPLAY1084.json',dict(status='PASS',graph=checks,filler=fchecks,plants=len(checks)+len(fchecks),artifact_checks=4*len(checks)+3*len(fchecks),fresh_synthetic_only=True,no_eye_run=True));clock('stage5_seed_replay_complete',plants=len(checks)+len(fchecks));checkpoint('recount every witness null grade seal and replay frozen synthetic seeds')
if __name__=='__main__':main()
