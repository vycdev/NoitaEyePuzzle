from m87_1091_source import *
from m87_1091_census import solve,select

def exclusion(m,truth,child):
 canonical=encode(m,truth,list(range(m['n'])));f={};inv={}
 for b,(r,s) in enumerate(zip(canonical,child)):
  for t,(x,y) in enumerate(zip(r,s)):
   if x in f and f[x]!=y or y in inv and inv[y]!=x:
    return dict(body=b,offset=t,site=x,glyph=y,previous_glyph=f.get(x),previous_site=inv.get(y),all_namings_excluded=True,reset='Public clock resets0; no hidden reset key. Common coordinate shift is absorbed in arbitrary naming.')
   f[x]=y;inv[y]=x
 return None
# Identical locked-block proposal law; only the exact model exclusion adapter changes.
defs(ROOT/'scripts/m86_1084_nulls.py',{'make_null'},globals())
_kernel_null=make_null
def make_null(m,parent,seed,truth=None):
 child,cert=_kernel_null(m,parent,seed,truth)
 cert.pop('all83parent_resets_excluded',None)
 cert['parent_plaintext_all_namings_excluded']=truth is not None and cert['parent_plaintext_exclusion'] is not None
 return child,cert

def pushed(p):
 raw=subprocess.check_output(['git','show','origin/main:'+str(Path(p).relative_to(ROOT))],cwd=ROOT)
 assert hashlib.sha256(raw).hexdigest()==sha(p)

def freeze():
 clock('stage2_freeze_before');kept=read(R/'PROPOSALS1091.json')['kept'];assert read(R/'CONTROLS1091.json')['status']=='PASS'
 write(R/'DECODE_FREEZE1091.json',dict(before_any_recovery_plant=True,ordered=kept,tests=[dict(id=n,test='Exact free-naming census, no crib',hidden_update_bits=0) for n in kept],cap_seconds=120,class_cap=65536,source='Same joined-prose36fork/18copy constructor; pointwise-different4charW1windows, equal continuation28and36; frozen100000attemptbridgecap. All source keys/books once, no outcome redraw. Full source facts required as in development.',source_slots=dict(development=0,pilot={n:1+i for i,n in enumerate(kept)},gate='slots7,8,9 in first3passingpilotorder'),pilot_seeds={n:1091100000+10000*i for i,n in enumerate(kept)},gate_seeds={n:1091200000+10000*i for i,n in enumerate(kept)},naming_seed_offset=3000,null_seed_offset=1000,selector='Lexicographically least complete plaintext, then naming; no language training or answer based ranking. A27v3reportonly.',null='Unchanged1084strict block kernel: every detected span and border, fork boundaries and first49E1/W1fixed; histogram/length/fork/mask/no-double exact,>=30changes and global equality changes. Max10000draws; certify parent text impossible under any naming. No mixing/exchangeability claim. All4nulls must COMPLETEEMPTY.',success='At least3/4with>=1007/1027correct, fulltrueclasspresent and both lawfully reencrypt all9bodies; every residual thereby ciphertext-equivalent. Unique class needs exact recovery. Full frozen source facts required. All4nulls COMPLETEEMPTY; caps UNRESOLVED.',gates='At most3candidates: first3passingpilots in frozen order, even if their gates fail. Other pilotpassers have settled exact pilotcensuses and are deferred by gatecap.',sealing='Freeze and inputs pushed before solves; every output/selection pushed before separate grading process opens answers. Sameexecutorprocedural separation, noOSisolationclaim.',eye='Only freshgatepass; fournewEyeparentnulls beforeoneparentcall. Same120seconds/65536classes. Consume guard once; print allclassesorlexicalfirst5ifmore and A27v3reportonly, independent reencryption every witness. Readabletext stops Tier1.',files=[pin(ROOT/'scripts'/p) for p in ['m87_1091_models.py','m87_1091_census.py','m87_1091_source.py','m87_1091_campaign.py','m87_1091_controls.py','m86_1084_nulls.py','rt1065_controls.py','rt1065_native.cpp']],controls=pin(R/'CONTROLS1091.json'),proposals=pin(R/'PROPOSALS1091.json')))
 checkpoint('stage2 freeze exact free-naming tests source nulls selection and owner gate')

def prepare(name,phase):
 clock('stage2_prepare_before',recipe=name,phase=phase);pushed(R/'DECODE_FREEZE1091.json');f=read(R/'DECODE_FREEZE1091.json');m=recipe(name)
 if phase=='gate':
  eligible=[n for n in f['ordered'] if (R/f'{n}_pilot_GRADE1091.json').exists() and read(R/f'{n}_pilot_GRADE1091.json')['passed']][:3]
  assert name in eligible;slot=7+eligible.index(name)
 else:slot=f['source_slots']['pilot'][name]
 books=sources(slot,f'{name}_{phase}');cases=[];usedkeys=[]
 for p in R.glob('*_INPUT_SEAL1091.json'):
  for c in read(p).get('cases',[]):
   if 'naming_sha256' in c:usedkeys.append(c['naming_sha256'])
 for k,b in enumerate(books):
  seed=f[phase+'_seeds'][name]+k;pt,prov,copies=source_join(seed,(ROOT/b['normalized']['path']).read_text());sig=list(range(83));random.Random(seed+3000).shuffle(sig);kh=hashlib.sha256(canon(sig).encode()).hexdigest();assert kh not in usedkeys;usedkeys.append(kh);ct=encode(m,pt,sig);child,cert=make_null(m,ct,seed+1000,truth=pt);ms,hits=measures(ct,copies);checks=facts(ms)
  inp=G/f'inputs/{name}_{phase}_plant{k}.json';ans=G/f'answers/{name}_{phase}_{k}.json';nul=G/f'inputs/{name}_{phase}_null{k}.json';cp=R/f'{name}_{phase}_NULLCERT{k}_1091.json'
  write(inp,dict(ciphertext=ct));write(ans,dict(plaintext=pt,naming=sig,book=b['book'],provenance=prov));write(nul,dict(ciphertext=child));write(cp,cert)
  cases.append(dict(i=k,seed=seed,book=b['book'],naming_sha256=kh,plant=pin(inp),answer=pin(ans),null=pin(nul),certificate=pin(cp),facts=ms,fact_checks=checks,facts_pass=all(checks.values())))
 write(R/f'{name}_{phase}_INPUT_SEAL1091.json',dict(recipe=name,phase=phase,cases=cases,before_solving=True,fresh_books_and_keys=True,source=pin(R/f'{name}_{phase}_SOURCE1091.json')))
 checkpoint(f'{name} {phase} seal four fresh plants and locked-passage nulls')

def run(name,phase):
 clock('stage2_run_before',recipe=name,phase=phase);p=R/f'{name}_{phase}_INPUT_SEAL1091.json';pushed(p);m=recipe(name);calls=[]
 for row in read(p)['cases']:
  for kind in ['plant','null']:
   ct=read(ROOT/row[kind]['path'])['ciphertext'];obj,call=solve(m,ct,f'{name}_{phase}_{kind}{row["i"]}');selected=select(obj);sp=G/f'outputs/{name}_{phase}_{kind}{row["i"]}_selection.json';write(sp,dict(selected=selected));calls.append(dict(i=row['i'],kind=kind,call=call,selection=pin(sp)))
 write(R/f'{name}_{phase}_OUTPUT_SEAL1091.json',dict(recipe=name,phase=phase,calls=calls,all_outputs_before_answers=True))
 checkpoint(f'{name} {phase} seal exact census outputs before grading')

def grade(name,phase):
 clock('stage2_grade_before',recipe=name,phase=phase);p=R/f'{name}_{phase}_OUTPUT_SEAL1091.json';pushed(p);outs=read(p)['calls'];inp=R/f'{name}_{phase}_INPUT_SEAL1091.json';m=recipe(name);rows=[]
 for row in read(inp)['cases']:
  pc=next(c for c in outs if c['i']==row['i'] and c['kind']=='plant');nc=next(c for c in outs if c['i']==row['i'] and c['kind']=='null');o=read(ROOT/pc['call']['output']['path']);no=read(ROOT/nc['call']['output']['path']);ans=read(ROOT/row['answer']['path']);ct=read(ROOT/row['plant']['path'])['ciphertext'];w=read(ROOT/pc['selection']['path'])['selected'];truth=ans['plaintext'];texts={tuple(map(tuple,z['text'])) for z in o['witnesses']};true=tuple(map(tuple,truth)) in texts;complete=o['status']=='COMPLETE';cor=sum(a==b for r,s in zip(truth,w['text']) for a,b in zip(r,s)) if w else 0
  sr=bool(w) and encode(m,w['text'],w['naming'])==ct;tr=encode(m,truth,ans['naming'])==ct;certified=complete and true and sr and tr;res=[dict(body=i,offset=j,truth=a,selected=b) for i,(r,s) in enumerate(zip(truth,w['text'])) for j,(a,b) in enumerate(zip(r,s)) if a!=b] if w else[];ns=no['status']=='COMPLETE' and not no['witnesses'];success=certified and cor>=1007 and (len(texts)!=1 or cor==1027) and row['facts_pass']
  rows.append(dict(i=row['i'],book=row['book'],correct=cor,total=1027,exact=cor==1027,success=success,complete=complete,classes=len(texts),true_class_present=true,selected_reencrypts=sr,planted_reencrypts=tr,residuals_certified=certified,residuals=res if certified else[],null_silent=ns,null_complete=no['status']=='COMPLETE',null_classes=len(no['witnesses']),source_facts_pass=row['facts_pass'],fact_checks=row['fact_checks'],seconds=pc['call']['seconds']))
 successes=sum(r['success'] for r in rows);nullfail=sum(not r['null_silent'] for r in rows);passed=successes>=3 and nullfail==0
 write(R/f'{name}_{phase}_GRADE1091.json',dict(recipe=name,phase=phase,passed=passed,successes=successes,null_failures=nullfail,rows=rows,input_seal=pin(inp),output_seal=pin(p),verdict='PASS' if passed else 'UNRESOLVED' if any(not r['complete'] or not r['null_complete'] for r in rows) else phase.upper()+'_FAIL'))
 clock('stage2_cohort_complete',recipe=name,phase=phase,successes=successes,null_failures=nullfail,correct=[r['correct'] for r in rows],classes=[r['classes'] for r in rows]);checkpoint(f'{name} {phase} owner recoveries {successes} of4; {nullfail} null failures')
if __name__=='__main__':
 if sys.argv[1]=='freeze':freeze()
 else:globals()[sys.argv[1]](sys.argv[2],sys.argv[3])
