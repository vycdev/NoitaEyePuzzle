from instrument746 import *
import subprocess

def recounts():return {c:list(stream(G/('recount_'+c+'.jsonl'))) for c in COHORTS}
def stage2_finish():
 start=clock('stage2_tables_before');rs=recounts();st=load(D/'STAGE2_RECOUNT_CHECKPOINT.json');aud=load(D/'AUDIT_PHYSICAL_SLOW.json');rep=load(D/'SEED_REPLAY.json');diff=load(D/'DISCREPANCIES.json')
 for v in rs.values():adapter(v)
 archived644={(r['id'],r['trial']):r for r in stream(BULK['644']/'rows.jsonl')};extra=[]
 for r in rs['644']:
  a=archived644[r['id'],r['trial']]
  for field,expected in [('point',a['repeat_point']),('E',a['group_corner'] and a['repeat_point'])]:
   if canonical(r[field])!=canonical(expected):extra.append({'id':r['id'],'trial':r['trial'],'language':r['language'],'field':field,'independent':r[field],'archive_derived':expected})
 diff['fields'].extend(extra);diff['count']=len(diff['fields']);save('DISCREPANCIES.json',diff)
 save('644_DERIVED_EVENT_COMPARISON.json',{'rows':len(rs['644']),'point_compared_to':'repeat_point','E_compared_to':'archived group_corner AND repeat_point','discrepancies':extra,'histogram_note':'No component_histogram field in644 archive; independently rebuilt here and UF/BFS checked, not falsely claimed as an archived histogram comparison.'})
 ours=tension(rs['661'],D/'CONTROL_CHECKLIST.json');old=load(ROOT/'results/repeat_map_delay_tension_20261030/VERDICT.json');scope_old={s:old[s]['verdict'] for s in SCOPES};scope_new={s:ours[s]['verdict'] for s in SCOPES}
 complete=st['complete_scan'] and aud['physical_all43'] and aud['slow_completed']==aud['slow_required'] and sum(c['blocks'] for c in rep['cohorts'])==40
 controls=all(e['status']=='DONE' for e in state(D/'CONTROL_CHECKLIST.json')['entries'] if e['role']=='VERDICT')
 label=replication(controls,complete,scope_old,scope_new,diff['fields'])
 summaries={c:summary(v) for c,v in rs.items()};comparisons=[]
 for scope in SCOPES:
  archive=load(ROOT/'results/repeat_map_delay_tension_20261030'/('SUMMARY_'+scope.upper()+'.json'))
  for arm,z in summaries['661'][scope].items():
   a=archive[arm]
   for f in ('joint','group_corner','E','point'):
    assert all(canonical(z[f][k])==canonical(a[f][k]) for k in ('count','n','exact95')),(scope,arm,f,z[f],a[f]);comparisons.append([scope,arm,f])
   for f in ('R','J','M','S2','E8'):
    for part in ('overall','corners'):
     for stat in ('q025','median','q975'):assert canonical(z['features'][f][part][stat])==canonical(a['features'][f][part][stat]),(scope,arm,f,part,stat)
   assert canonical(z['pooled_component_sizes'])==canonical(a['pooled_component_sizes'])
  archive644=load(ROOT/'results/r63_held_out_card_20261030'/('SUMMARY_'+scope.upper()+'.json'))
  for arm,z in summaries['644'][scope].items():
   a=archive644[arm];assert z['n']==a['n'] and z['joint']['count']==a['joints'] and z['group_corner']['count']==a['corners']
   assert z['group_corner']['exact95']==a['corner_exact95']
   for f in ('R','J','M','S2','E8'):
    for part in ('overall','corners'):
     for stat in ('q025','median','q975'):assert canonical(z['features'][f][part][stat])==canonical(a['features'][f][part][stat]),('644',scope,arm,f,part,stat)
 for c in COHORTS:
  save('RECOUNT_SUMMARY_'+c+'.json',summaries[c]);(D/('RECOUNT_'+c+'.md')).write_text(render(summaries[c]))
 save('REPLICATION.json',{'label':label,'discrepancies':diff['count'],'archived_verdicts':scope_old,'independent_verdicts':scope_new,'frozen_rule_recomputed':ours,'complete_requirements':complete,'summary_event_fields_compared':comparisons,'summary_RJM_S2_E8_quantiles_and_pooled_histograms_canonical_equal':True,'rows':{c:len(v) for c,v in rs.items()},'instrument_check_not_fresh_evidence':True});clock('stage2_checkpoint')

def stage3():
 start=clock('stage3_before');rs=recounts()
 # Bounded novelty check on committed relevant-note names, not excluded in-flight work.
 paths=subprocess.run(['git','ls-files','notes/*REPEAT_MAP*','notes/*R63*','notes/*BAND*'],capture_output=True,text=True,check=True).stdout.splitlines()
 p=subprocess.run(['git','grep','-n','-e','banded corner','-e','in-band common','-e','band split','HEAD','--',*paths],capture_output=True,text=True)
 assert p.returncode in (0,1);save('BAND_NOVELTY_CHECK.json',{'paths':paths,'patterns':['banded corner','in-band common','band split'],'matches':p.stdout.splitlines(),'no_matching_prior_table_in_relevant_committed_notes':p.returncode==1,'scope':'bounded relevant committed note audit;741 cross table already known, on a different cohort; not a universal novelty claim','excluded744_745':'not read'})
 caps={}
 for scope in SCOPES:
  a=by_pair(rs['661'],'R_6_3','K0',scope);b=by_pair(rs['644'],'R_6_3','R_6_3_NULL',scope);common=[(x,y) for x,y in b if x['band'] and y['band']]
  caps[scope]={}
  for name,pairs in [('vs_K0_all',a),('vs_own_null_all',b),('vs_own_null_inband_common',common)]:
   caps[scope][name]={field:necessary_cap(len(pairs),sum(x[field] for x,y in pairs),sum(y[field] for x,y in pairs)) for field in ('group_corner','banded_context_corner')}
 save('NECESSARY_TEST_CAPS.json',{'before_final_p_tables':True,'caps':caps,'exact_unconstrained_cap':'1/2^n, with n recorded in each table; numeric0 with underflow flag is not an exact zero. Six favorable discordances give1/64=.015625; seven give1/128=.0078125.','unpowered_rule':'distribution-free best-case cap2^-n; fewer7 common blocks cannot attainp<.01. Fixed-margin coupling caps also reported; no 80% power claim or causal inference.'})
 bt=band_tables(rs['661']);save('BAND_SPLIT.json',bt)
 crosses={};boots={}
 for scope in SCOPES:
  ps=by_pair(rs['644'],'R_6_3','R_6_3_NULL',scope);common=[(a,b) for a,b in ps if a['band'] and b['band']]
  crosses[scope]={field:cross_table(ps,field) for field in ('group_corner','context_corner','banded_context_corner','E')}
  for i,field in enumerate(('group_corner','banded_context_corner')):
   boots[scope+'_'+field+'_vs_null_all']=bootstrap_contrast(ps,field,746050000+100*SCOPES.index(scope)+i)
   boots[scope+'_'+field+'_vs_null_both_band']=bootstrap_contrast(common,field,746051000+100*SCOPES.index(scope)+i)
  for i,arm in enumerate(ORDER[1:]):
   ps=by_pair(rs['661'],arm,'K0',scope)
   for j,field in enumerate(('group_corner','banded_context_corner')):boots[scope+'_'+arm+'_'+field+'_vs_K0']=bootstrap_contrast(ps,field,746052000+100*SCOPES.index(scope)+i*2+j)
 save('NULL_BAND_CROSS_644.json',{'R63':crosses,'K0_own_null':'UNAVAILABLE: no K0_NULL in committed644 jobs or rows; no new draw authorized'})
 save('BAND_BOOTSTRAP.json',boots)
 labels={field:band_final(rs['661'],rs['644'],D/'CONTROL_CHECKLIST.json',field) for field in ('group_corner','banded_context_corner')};save('BAND_VERDICT.json',{'conventions':labels,'definition_conflict':'archived corner already requires45<=S2<=95; task scalar/floor<=66 corner is separately labelled, never substituted into661','scoreboard':'lead review only; no automatic weight applied'})
 lines=['|Scope|Arm|n|Archived corner <45 /45–66 /67–95|Context corner <45 /45–66|Archived E <45 /45–66 /67–95|','|---|---|---:|---|---|---|']
 for s in SCOPES:
  for a in ORDER:
   q=bt[s][a];v=lambda name,f:q[name][f]['count'];lines.append('|'+ '|'.join(map(str,[s,a,q['n'],' / '.join(str(v(b,'group_corner')) for b in ('below45','45to66','67to95')),' / '.join(str(v(b,'context_corner')) for b in ('below45','45to66')),' / '.join(str(v(b,'E')) for b in ('below45','45to66','67to95'))]))+'|')
 (D/'BAND_SPLIT.md').write_text('\n'.join(lines)+'\n');clock('stage3_main_checkpoint')

def stage4():
 start=clock('stage4_before');deadline=start+2400
 # This is the only raw Eye open. The declaration states no unexamined prediction.
 save('EYE_ACCESS_DECLARATION.json',{'prior_exposure':'All nine bodies, T24 and published histogram already exposed; no unexamined Eye prediction or holdout claim. L sensitivity and its rule posthoc to archived data.','purpose':'deterministic independent detector at22..26 only; no fitted key','raw_reads_authorized':1,'raw_hashes':0,'persist_raw_bodies':False,'loader':'standard json.load on data/derived/messages.json; values[1:] in published canonical order'})
 names=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
 with (ROOT/'data/derived/messages.json').open() as f:raw=json.load(f)
 S=[raw['messages'][n]['values'][1:] for n in names];del raw
 H=discover(S,24);z=union(passages(S,H));assert z==bfs(passages(S,H));point={f:z[f] for f in T}
 if point!=T:
  save('EYE_L_RECEIPT.json',{'raw_reads':1,'T24':point,'matches':False});save('SENSITIVITY.json',{'label':'NOT_RUN','reason':'T24 mismatch stops stage','T24':point});return
 points={};hist={}
 for minimum in (22,23,24,25,26):
  H=discover(S,minimum);q=union(passages(S,H));assert q==bfs(passages(S,H));points[str(minimum)]={f:q[f] for f in T};hist[str(minimum)]={'component_histogram':q['component_histogram'],'passages':len(H),'passage_lengths':dict(collections.Counter(str(h['length']) for h in H))}
 del S
 save('EYE_L_RECEIPT.json',{'raw_reads':1,'raw_hashes':0,'points':points,'histograms':hist,'T24_matches':True,'deterministic_no_fit':True})
 idx={c:{(a,t):at for a,t,at in rows} for c,rows in load(G/'index.json').items()}['661'];order=load(G/'trial_order.json')['661'];trials=[t for t in order if all((a,t) in idx for a in ('K0','R_6_3','R_8_0'))][:512];archive={(r['id'],r['trial']):r for r in stream(G/'recount_661.jsonl')};records=[];done=[]
 with (BULK['661']/'packets.jsonl').open('rb') as f:
  for t in trials:
   if time.monotonic()>deadline-90:break
   group=[]
   for arm in ('K0','R_6_3','R_8_0'):
    f.seek(idx[arm,t]);p=json.loads(f.readline());allH=discover(p['S'],22)
    for minimum in (22,23,24,25,26):
     H=[h for h in allH if h['length']>=minimum];z=union(passages(p['S'],H));assert z==bfs(passages(p['S'],H))
     if minimum==24:assert all(z[k]==archive[arm,t][k] for k in T)
     group.append({'trial':t,'id':arm,'L':minimum,'language':p['language'],'corner24':archive[arm,t]['group_corner'],'context_corner24':archive[arm,t]['context_corner'],**{k:z[k] for k in T}})
   records.extend(group);done.append(t)
   if len(done)%128==0:clock('stage4_'+str(len(done))+'_blocks')
 assert done
 with (G/'sensitivity_rows.jsonl').open('w') as f:
  for r in records:f.write(canonical(r)+'\n')
 report={};conditional={};placement={}
 for minimum in (22,23,24,25,26):
  report[str(minimum)]={};conditional[str(minimum)]={};placement[str(minimum)]={}
  for arm in ('K0','R_6_3','R_8_0'):
   vs=[r for r in records if r['L']==minimum and r['id']==arm];report[str(minimum)][arm]={k:dist([r[k] for r in vs]) for k in T};conditional[str(minimum)][arm]={k:dist([r[k] for r in vs if r['corner24']]) for k in T};placement[str(minimum)][arm]={}
   for part,subset in [('marginal',vs),('corner24',[r for r in vs if r['corner24']])]:
    placement[str(minimum)][arm][part]={k:{'n':len(subset),'below':sum(r[k]<points[str(minimum)][k] for r in subset),'equal':sum(r[k]==points[str(minimum)][k] for r in subset),'above':sum(r[k]>points[str(minimum)][k] for r in subset),'inside_central95':bool(subset) and quant([r[k] for r in subset],.025)<=points[str(minimum)][k]<=quant([r[k] for r in subset],.975)} for k in T}
 label=sensitivity_label(points,report);broken=[minimum for minimum in points if not(report[minimum]['R_6_3']['J']['q975']<points[minimum]['J'] and report[minimum]['K0']['J']['q025']<=points[minimum]['J']<=report[minimum]['K0']['J']['q975'])]
 save('SENSITIVITY.json',{'label':label,'broken_L':broken,'blocks_requested':512,'blocks_completed':len(done),'trials':done,'languages':dict(collections.Counter(archive['K0',t]['language'] for t in done)),'T_L':points,'marginal':report,'within_frozen_corner24':conditional,'placement':placement,'report_only_posthoc':True,'seconds':time.monotonic()-start});clock('stage4_checkpoint')

def stage5():
 start=clock('stage5_before');rs=recounts();z={c:census(v) for c,v in rs.items()};eye=load(D/'TARGET_RECEIPT_CHECK.json');z['Eye']={'R':363,'J':111,'M':252,'histogram':eye['histogram'],'mean_class_size':363/111,'max_class_le5':True,'max_class_le5_and_Jge111':True,'single_observation_not_a_rate':True};save('CLASS_SIZE_CENSUS.json',z);clock('stage5_checkpoint')

if __name__=='__main__':{'stage2':stage2_finish,'stage3':stage3,'stage4':stage4,'stage5':stage5}[__import__('sys').argv[1]]()
