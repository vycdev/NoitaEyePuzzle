"""Finite exact orthography expansion, with fresh pilot and owner-gated Eye use."""
from tol1001_common import *
from tol1001_source import *
from tol1001_search import call
from tol1001_nulls import null904

def expanded(name,model,A,ct,entry,shape=188):
 rows=[];hs=[]
 for j,(tag,known)in enumerate(variants(entry,A,shape)):
  s,h=call(f'{name}_v{j}',model,A,ct,known,cap=60);rows.append(dict(variant=tag,**s));hs += [dict(variant=tag,call=s['name'],**x)for x in h]
 return rows,hs

def pilot():
 clock('fallback_pilot_before');assert read(R/'PILOT1001.json')['label']=='TOL_POWERLESS';src=read(R/'SOURCES1001.json');out=[]
 for A in [27,30]:
  real,_=menus(A);jobs=[];certs=[]
  for i,book in enumerate([b for b in src['books']if b['A']==A][:2]):
   rng=random.Random(1001200000+100*A+i);idx=rng.randrange(len(real));tag=['swap_vw','swap_ck'][i]
   known=next(c for t,c in variants(real[idx],A,188)if t==tag)if any(t==tag for t,c in variants(real[idx],A,188))else crib(real[idx],A,188)
   ans,ct=make('M61_A4',A,book['book'],known,1001210000+100*A+i);ans.update(hidden_index=idx,variant=tag);write(G/'answers'/f'fallback_pilot_{A}_{i}.json',ans)
   wrong=rng.choice([j for j in range(len(real))if j!=idx]);nul,cert=null904(ct,1001220000+100*A+i,PAIRS);assert nul is not None,cert;certs.append(cert)
   jobs += [('plant',i,ct,real[idx]),('wrong',i,ct,real[wrong]),('null',i,nul,real[idx])]
  write(R/f'FALLBACK_PILOT_NULLS_{A}.json',certs);rows=[];hits=[]
  for kind,i,ct,entry in jobs:
   ss,hh=expanded(f'FBP_{A}_{kind}{i}','M61_A4',A,ct,entry);rows += [dict(kind=kind,plant=i,**s)for s in ss];hits += [dict(kind=kind,plant=i,**h)for h in hh]
  write(R/f'FALLBACK_PILOT_OUTPUT_SEAL_{A}.json',dict(outputs=[dict(name=s['name'],sha256=s['output_sha256'])for s in rows],sealed_before_grading=True));grades=[]
  for i in range(2):
   ans=read(G/'answers'/f'fallback_pilot_{A}_{i}.json');hh=sorted([h for h in hits if h['kind']=='plant'and h['plant']==i],key=lambda h:(h['w'],h['q']))
   grades.append(dict(plant=i,exact=bool(hh)and hh[0]['text']==ans['text'],correct=sum(a==b for x,y in zip(hh[0]['text'],ans['text'])for a,b in zip(x,y))if hh else 0))
  negative=[s for s in rows if s['kind']!='plant'];passed=all(g['exact']for g in grades)and all(s['status']=='EMPTY'for s in negative)
  item=dict(A=A,model='M61_A4',shape=188,e=0,orth=False,passed=passed,grades=grades,calls=len(rows),caps=sum(not s['exhaustive']for s in rows),negative_keys=sum(s['hits']for s in negative));out.append(item);write(R/'FALLBACK_PILOT1001.json',dict(rows=out));clock('fallback_pilot_alphabet_checkpoint',A=A,passed=passed)
  if passed:
   prices=[]
   for i,idx in enumerate(random.Random(1001230000+A).sample(range(len(real)),16)):
    ss,hh=expanded(f'PRICE_{A}_{i}','M61_A4',A,jobs[0][2],real[idx]);prices.append(dict(index=idx,seconds=sum(s['wall_seconds']for s in ss),calls=len(ss),keys=len(hh),caps=sum(not s['exhaustive']for s in ss)))
   ordered=sorted(p['seconds']for p in prices);p95=ordered[-1];write(R/f'PRICE1001_{A}.json',dict(prices=prices,median=(ordered[7]+ordered[8])/2,p95=p95,forecast_gate_seconds=252*p95+240,forecast_eye_seconds=4200*p95,rule='16 seeded wrong parents; aggregate expansion time; nearest rank95%=max; four positive caps reserve'))
 clock('fallback_pilot_checkpoint')

def freeze():
 clock('stage3_freeze_before');pilot=read(R/'FALLBACK_PILOT1001.json');cells=[]
 for item in pilot['rows']:
  if not item['passed']:continue
  price=read(R/f'PRICE1001_{item["A"]}.json');cells.append(dict(**item,**{k:v for k,v in price.items()if k!='prices'}))
 freeze=dict(cells=cells,packet=read(ROOT/'results/free_prior_menu_991_20261104/FREEZE991_V2.json')['packet'],build=read(R/'BUILD1001.json'),solver_sha256=sha(ROOT/'scripts/tol1001_engine.cpp'),binary_sha256=sha(G/'engine'),orthography_sha256=sha(R/'ORTHOGRAPHY1001.md'),source_sha256=sha(R/'SOURCES1001.json'),menu_index_sha256=sha(ROOT/'results/marathon68_980_20261103/MENU_INDEX980.json'),cap_seconds=60,witness_limit=1000,selection='lexicographically smallest(keyword,naming) among all complete witnesses emitted by all variants/21 parent entries within each call cap; no language score; capped positive census may count',gate='four final disjoint fresh books per alphabet; true hidden parent uniformly chosen among2000;20 seeded wrong parents; two certified structural nulls per plant each consuming the same21parents; all outputs sealed globally per alphabet before answers. >=3of4 correct>=1007/1027; every residual has both-legal-key physical exact re-encryption; unique plaintext requires exact. All wrong/null calls must exhaust empty. No retries.',seeds=dict(hidden='1001300000+100A+i',source='1001310000+100A+i; key+1000',menu='1001320000+100A+i',null='1001330000+100A+4i+k',eye_null='1001900000+4j+i;j=0 A27,1 A30',eye_menu='1001910000+100j+i'),variant_for_plants='cycle swap_vw,swap_ck,swap_vw,swap_ck, applied globally to frozen menu prefix; if transform identical, retain identity; no source text scoring',eye='only admitted alphabet after gate and all4certified parentnulls each500seededrealparents exhaustempty; ONE frozen9802000real+200decoyparentmenu with deterministic variants, same e0/shape188/A4/cap. Any witness stops search, separately reencrpyts and fixed-key replays, then root reviews text.',limits='serial1worker; all elapsed charged conservative machine<=200min,awake<=240min; gates by170min,Eye by215min,but200machine limit dominates; reserve300scloseout; gate/eye forecast must fit before starting',blinding='same-executor procedural input/output seals; not OS or human blindness',script_hashes={p.name:sha(p)for p in sorted((ROOT/'scripts').glob('tol1001_*.py'))})
 write(R/'FREEZE1001.json',freeze)
 (R/'GATE1001.md').write_text('# Frozen fallback owner gate1001\n\n'+json.dumps(freeze,indent=2,sort_keys=True)+'\n')
 (R/'EYE_RUN1001.md').write_text('# Frozen fallback Eye run1001\n\n'+json.dumps({k:freeze[k]for k in ['cells','solver_sha256','binary_sha256','orthography_sha256','menu_index_sha256','cap_seconds','selection','gate','seeds','eye','limits','blinding']},indent=2,sort_keys=True)+'\n')
 clock('stage3_freeze_checkpoint',cells=len(cells))

def gate():
 clock('stage3_gate_before');f=read(R/'FREEZE1001.json');from tol1001_eye import freeze_check;freeze_check(f);assert read(R/'FREEZE_PUSHED1001.json')['pushed'];src=read(R/'SOURCES1001.json');out=[]
 for cell in f['cells']:
  A=cell['A'];check(cell['forecast_gate_seconds']+cell['forecast_eye_seconds'],300);real,_=menus(A);jobs=[];certs=[];seals=[]
  for i,book in enumerate([b for b in src['books']if b['A']==A][2:]):
   idx=random.Random(1001300000+100*A+i).randrange(len(real));vv=variants(real[idx],A,188);tag=['swap_vw','swap_ck'][i%2];known=next((c for t,c in vv if t==tag),crib(real[idx],A,188))
   ans,ct=make('M61_A4',A,book['book'],known,1001310000+100*A+i);ans.update(hidden_index=idx,variant=tag);ap=G/'answers'/f'gate_{A}_{i}.json';write(ap,ans);seals.append(dict(path=str(ap.relative_to(ROOT)),sha256=sha(ap)))
   indices=sorted(random.Random(1001320000+100*A+i).sample([j for j in range(len(real))if j!=idx],20)+[idx]);write(G/'inputs'/f'gate_{A}_{i}.json',dict(ciphertext=ct,indices=indices))
   jobs.append((f'p{i}',i,ct,indices))
   for k in range(2):
    nul,cert=null904(ct,1001330000+100*A+4*i+k,PAIRS);assert nul is not None,cert;certs.append(dict(plant=i,null=k,**cert));jobs.append((f'n{i}_{k}',i,nul,indices))
  write(R/f'GATE_INPUT_SEAL1001_{A}.json',dict(answers=seals,packets=[dict(tag=tag,ciphertext_sha256=digest(ct),indices=ind)for tag,i,ct,ind in jobs]));write(R/f'GATE_NULLS1001_{A}.json',certs);rows=[];witnesses=[]
  for tag,i,ct,indices in jobs:
   for idx in indices:
    ss,hh=expanded(f'GATE_{A}_{tag}_m{idx:04d}','M61_A4',A,ct,real[idx]);rows += [dict(tag=tag,plant=i,index=idx,**s)for s in ss];witnesses += [dict(tag=tag,plant=i,index=idx,**h)for h in hh]
  write(R/f'GATE_OUTPUT_SEAL1001_{A}.json',dict(outputs=[dict(name=s['name'],sha256=s['output_sha256'])for s in rows],sealed_before_answer_read=True));grades=[]
  for i in range(4):
   ans=read(G/'answers'/f'gate_{A}_{i}.json');ct=read(G/'inputs'/f'gate_{A}_{i}.json')['ciphertext'];hh=sorted([h for h in witnesses if h['tag']==f'p{i}'],key=lambda h:(h['w'],h['q']));negative=[s for s in rows if s['plant']==i and(s['tag']!=f'p{i}'or s['index']!=ans['hidden_index'])]
   correct=sum(a==b for x,y in zip(hh[0]['text'],ans['text'])for a,b in zip(x,y))if hh else 0;residuals=[[b,t,a,z]for b,(x,y)in enumerate(zip(ans['text'],hh[0]['text']))for t,(a,z)in enumerate(zip(x,y))if a!=z]if hh else[]
   if hh:
    replay('M61_A4',ans['w'],ans['q'],ans['text'],ct,A);replay('M61_A4',hh[0]['w'],hh[0]['q'],hh[0]['text'],ct,A)
   clean=all(s['status']=='EMPTY'for s in negative);unique_text=bool(hh)and all(s['exhaustive']for s in rows if s['tag']==f'p{i}')and len({tuple(map(tuple,h['text']))for h in witnesses if h['tag']==f'p{i}'})==1
   recovered=bool(hh)and correct>=1007 and clean and(not unique_text or correct==1027)
   grades.append(dict(plant=i,correct=correct,exact=correct==1027,passed=recovered,negative_keys=sum(s['hits']for s in negative),negative_caps=sum(not s['exhaustive']for s in negative),selected_call=hh[0]['call']if hh else None,residuals=residuals,both_legal_keys_exactly_reencrypt=bool(hh),plaintext_unique_in_exhaustive_call_set=unique_text,positive_caps=sum(not s['exhaustive']for s in rows if s['tag']==f'p{i}'and s['index']==ans['hidden_index'])))
  passed=sum(g['passed']for g in grades)>=3 and all(g['negative_keys']==g['negative_caps']==0 for g in grades)
  result=dict(A=A,model='M61_A4',shape=188,e=0,fallback=True,passed=passed,grades=grades,calls=len(rows),parent_entry_calls=252,keys=sum(s['hits']for s in rows),caps=sum(not s['exhaustive']for s in rows));out.append(result);write(R/'GATE1001_RESULT.json',dict(rows=out,authorized=[r['A']for r in out if r['passed']]));clock('stage3_gate_alphabet_checkpoint',A=A,passed=passed,calls=len(rows))
 clock('stage3_checkpoint')

if __name__=='__main__':
 {'pilot':pilot,'freeze':freeze,'gate':gate}[sys.argv[1]]()
