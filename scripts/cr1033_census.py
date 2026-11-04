"""Frozen null-first counts-only opening-menu census; no fitted naming search."""
from cr1033_models import *
from cr1033_nulls import null
def freeze():
 clock('stage2_freeze_before');controls=read(R/'CONTROLS1033.json');models=controls['passing_rules']
 assert all(s['status']in['PASS','FAILED_CONTROL']for s in controls['summaries'])
 pins=read(R/'PINS1033.json');menu=next(p for p in pins['files']if p['path'].endswith('EYE_MENU_A27.json'))
 write(R/'CENSUS_PROTOCOL1033.json',dict(status='FROZEN_BEFORE_EYE_READ',utc=dt.datetime.now(dt.timezone.utc).isoformat(),rules=models,uncensused=read(R/'PRICING1033.json')['uncensused'],menu=menu,entry_count=1534,alphabet=ALPH,shape=SHAPE,crib_letters=151,keywords=729,keyword_form='x,k,0,0; x,k in0..26; numeric root id27*x+k',eye_packet_sha256=pins['eye_packet_sha256'],cap_seconds_per_entry=30,aggregate_census_cap_machine_minutes=110,absolute_stage2_cutoff_charged_minutes=140,nulls_per_entry=1,null_seeds='1033900000+4*j+i with i=0',null_law='Pinned1030/959/947/759 Eye-parent null builder; preserve lengths, all83labels, per-body histograms, no doubles, all36forks, detected blocks/borders, fixed known openings and first divergence, at least30 changes and10percent free changes. Exact kernel and certificate checks; no redraw.',order='Generate all1534 nulls once. For each rule in frozen order run all nulls, seal counts, then all Eye entries. No language, fitting, naming branch or key output in either census.',comparison=dict(test='one-sided exact paired discordance binomial (McNemar conditional)',alternative='Eye has more surviving entries than its matched nulls',statistic='E=number Eye-only surviving pairs; N=number null-only surviving pairs; p=P[Binomial(E+N,0.5)>=E],p=1 if E+N=0',signal='p<0.01 is the only census SIGNAL criterion; all other summaries descriptive',limitations='Conditioned nulls and overlapping menu entries do not establish independent random samples or a cipher-family inference. The frozen threshold is a menu-level diagnostic.'),recheck='Seed1033920000+rule_index;50 randomly sampled dead Eye entries plus50 dead nulls where available; every surviving entry under either kind, full729roots, independent1032-style physical position checker. Compare entire root sets.',reading_rule='0 roots is LEGALITY_EMPTY for that menu entry under that rule; survivor is root-compatible and may not extend to any complete key; cap is UNRESOLVED, never dead; no family-wide exclusion.',next_stages='Only rules with Eye survivors enter a frozen4case ordinary synthetic power pilot at300seconds per P1 call (ANNEAL60 then LDS240). A pass3/4 and nulls empty admits a fresh4English owner gate,>=98percent plus two-key equivalence and exact re-encryption. Only that pass admits one null-first Eye naming run.',implementations=[pin(ROOT/'scripts'/s)for s in['cr1033_models.py','cr1033_physical.py','cr1033_roots.cpp','cr1033_checker.cpp','cr1033_nulls.py']],binaries=[pin(G/'root_engine'),pin(G/'physical_checker')],tables=[pin(tablepath(m))for m in models]))
 clock('stage2_protocol_frozen',rules=models)
def run():
 clock('stage2_before');f=read(R/'CENSUS_PROTOCOL1033.json');assert f['status']=='FROZEN_BEFORE_EYE_READ'
 for p in f['implementations']+f['binaries']+f['tables']:assert sha(p['path'])==p['sha256']
 assert sha(f['menu']['path'])==f['menu']['sha256'];menu=read(f['menu']['path']);entries=[e for e in menu['real']if e['eligible']]+menu['D1'];assert len(entries)==1534
 pp=H3/'results/finnish_natural_1004_20261104/generated/EYE_INPUT.json'
 if not pp.exists():pp=ROOT/'results/finnish_natural_1004_20261104/generated/EYE_INPUT.json'
 assert sha(pp)==f['eye_packet_sha256'];raw=pp.read_bytes();(G/'EYE_INPUT1033.json').write_bytes(raw);parent=json.loads(raw)['ciphertext'];assert list(map(len,parent))==L
 write(R/'EYE_ACCESS1033.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),input=pin(pp),protocol=pin(R/'CENSUS_PROTOCOL1033.json'),reason='Owner-authorized frozen legality census only, no naming or language fit',prior_all_nine_facts='959 framing;1013/1019 frozen1534opening menu at151letters;1019/1023 A4 deaths;1030 CL census. These are not held-out message-nine predictions.',unexamined_prediction='Under each frozen changed rule does any frozen menu opening retain a compatible keyword root, and is its survivor incidence greater than matched Eye-parent nulls by the frozen exact test?'))
 started=time.monotonic();deadline=min(started+110*60,time.monotonic()+max(0,140-(dt.datetime.now(dt.timezone.utc)-START).total_seconds()/60)*60)
 nullpackets=[];parents=[];nullcerts=[]
 with(G/'EYE_NULLS1033.jsonl').open('w')as out:
  for j,e in enumerate(entries):
   cr=[[ALPH.index(c)for c in s]for s in e['prefixes']];assert list(map(len,cr))==SHAPE
   child,cert=null(parent,1033900000+4*j);assert all(cert['checks'].values())
   out.write(json.dumps(dict(entry=j,ciphertext=child,certificate=cert),separators=(',',':'))+'\n')
   nullpackets.append(packet(child,cr));parents.append(packet(parent,cr));nullcerts.append(dict(entry=j,seed=cert['seed'],changed=cert['changed'],checks=cert['checks']))
   if j%300==0:clock('stage2_null_build_progress',entries=j)
 write(R/'NULL_SEAL1033.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_any_eye_census=True,entries=1534,bulk=pin(G/'EYE_NULLS1033.jsonl'),all_certified=True,minimum_changes=min(c['changed']for c in nullcerts),null_builder=pin(ROOT/'scripts/cl1030_nulls.py')))
 from scipy.stats import binomtest
 summaries=[];rechecks=[]
 for mi,model in enumerate(f['rules']):
  clock('stage2_rule_before',model=model);records=[];outputs={};calls=[]
  for kind,packets in [('null',nullpackets),('eye',parents)]:
   remaining=deadline-time.monotonic()
   if remaining>0:out,call=batch('census_'+model+'_'+kind,model,packets,timeout_seconds=remaining);calls.append(call)
   else:out=[]
   outputs[kind]=out
   for j,e in enumerate(entries):
    o=out[j]if j<len(out)else dict(status='UNRESOLVED',survivor_ids=[],words=0)
    complete=o['status']=='ROOT_CENSUS'and o['words']==729
    if complete:assert o.get('language_evaluations')==0 and o.get('naming_branches')==0 and o.get('key_outputs')==0
    records.append(dict(entry=j,id=e.get('id',str(j)),kind=kind,status='COMPLETE'if complete else'UNRESOLVED',surviving_keyword_count=len(o['survivor_ids'])if complete else None,surviving_keyword_ids=o['survivor_ids'],words=o['words']))
   write(R/f'{model}_{kind.upper()}_SEAL1033.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_Eye_pass=kind=='null',returned=len(out),output=calls[-1]['output']if out else None))
   clock('stage2_kind_complete',model=model,kind=kind,returned=len(out))
  path=R/f'CENSUS_{model}1033.jsonl';path.write_text(''.join(json.dumps(r,separators=(',',':'))+'\n'for r in records))
  complete=all(r['status']=='COMPLETE'for r in records);eye=[r for r in records if r['kind']=='eye'];ns=[r for r in records if r['kind']=='null']
  ea=sum(bool(r['surviving_keyword_count'])for r in eye);na=sum(bool(r['surviving_keyword_count'])for r in ns)
  E=sum(bool(e['surviving_keyword_count'])and not n['surviving_keyword_count']for e,n in zip(eye,ns));N=sum(bool(n['surviving_keyword_count'])and not e['surviving_keyword_count']for e,n in zip(eye,ns))
  p=float(binomtest(E,E+N,0.5,alternative='greater').pvalue)if complete and E+N else 1.0 if complete else None
  rng=random.Random(1033920000+mi);selected=[]
  for rows in[eye,ns]:
   dead=[r for r in rows if r['status']=='COMPLETE'and r['surviving_keyword_count']==0];selected+=rng.sample(dead,min(50,len(dead)));selected +=[r for r in rows if r['status']=='COMPLETE'and r['surviving_keyword_count']]
  # All survivors and sampled dead roots are checked before a pilot can begin.
  if selected:
   checkpackets=[(parents if r['kind']=='eye'else nullpackets)[r['entry']]for r in selected];out,rec=batch('independent_'+model,model,checkpackets,independent=True)
   assert all(o['status']=='ROOT_CENSUS'and o['survivor_ids']==r['surviving_keyword_ids']for o,r in zip(out,selected)),('ROOT_CHECK_DISAGREEMENT',model)
   rechecks.append(dict(model=model,status='PASS',dead_eye=sum(r['kind']=='eye'and not r['surviving_keyword_count']for r in selected),dead_null=sum(r['kind']=='null'and not r['surviving_keyword_count']for r in selected),surviving_entries=sum(bool(r['surviving_keyword_count'])for r in selected),call=rec))
  summary=dict(model=model,status='COMPLETE'if complete else'UNRESOLVED',verdict='LEGALITY_EMPTY'if complete and ea==0 else'OPEN'if complete else'UNRESOLVED',eye_surviving_entries=ea,null_surviving_entries=na,eye_surviving_roots=sum(r['surviving_keyword_count']or 0 for r in eye),null_surviving_roots=sum(r['surviving_keyword_count']or 0 for r in ns),eye_entries=1534,null_entries=1534,eye_only=E,null_only=N,one_sided_exact_p=p,SIGNAL=complete and p<0.01,unresolved=sum(r['status']=='UNRESOLVED'for r in records),records=pin(path),calls=calls)
  summaries.append(summary);write(R/'CENSUS1033.json',dict(status='IN_PROGRESS',rules=summaries,rechecks=rechecks,language_calls=0,naming_branches=0,key_outputs=0))
 write(R/'CENSUS1033.json',dict(status='COMPLETE'if all(s['status']=='COMPLETE'for s in summaries)else'UNRESOLVED',rules=summaries,rechecks=rechecks,nulls_constructed=1534,null_seed_law=f['null_seeds'],language_calls=0,naming_branches=0,key_outputs=0,scope='Frozen menu and keyword domain only. Roots do not certify complete legal keys. Null law is feasibility conditioned, without a mixing or independent-menu guarantee.'))
 clock('stage2_complete',summaries=[dict(model=s['model'],eye=s['eye_surviving_entries'],null=s['null_surviving_entries'],p=s['one_sided_exact_p'],status=s['status'])for s in summaries])
if __name__=='__main__':{'freeze':freeze,'run':run}[sys.argv[1]]()
