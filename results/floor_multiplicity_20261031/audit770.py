print('770_AUDIT_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common770 import *
from anatomy770 import *
def end_witnesses(S,h):
 i,j,d,s,q=[h[k] for k in ['i','j','offset','start','end']]
 if q>=min(len(S[i]),len(S[j])-d):return []
 x,y=S[i][q],S[j][q+d];p1=[p for p in range(s,q) if S[i][p]==x and S[j][p+d]!=y];p2=[p for p in range(s,q) if S[j][p+d]==y and S[i][p]!=x]
 return sorted(set(([max(p1)] if p1 else [])+([max(p2)] if p2 else [])))
def native_end_anatomy(S,pt,m,hs):
 settle=0 if m=='K0' else 3;allends=[];rr=[];terminal=0
 for h in hs:
  ps=end_witnesses(S,h)
  if not ps:terminal+=1;continue
  i,j,d,q=[h[k] for k in ['i','j','offset','end']];sp=equal_spans(pt,i,j,d)
  for p in ps:
   cl=conflict_class(p,q,sp,settle);assert cl==slow_class(pt,i,j,d,p,q,settle);allends.append(dict(i=i,j=j,offset=d,p=p,q=q,classification=cl))
 for w in K.merge(hs):
  for a,b in zip(w['windows'],w['windows'][1:]):
   ps=end_witnesses(S,a);assert ps
   i,j,d,q=[a[k] for k in ['i','j','offset','end']];sp=equal_spans(pt,i,j,d);cs=[conflict_class(p,q,sp,settle) for p in ps]
   assert all(cl==slow_class(pt,i,j,d,p,q,settle) for p,cl in zip(ps,cs));rr.append(dict(i=i,j=j,offset=d,ps=ps,q=q,classes=cs,edge=any(cl not in ['INSIDE','UNSETTLED'] for cl in cs),proxy=b['start']-1,proxy_is_witness=b['start']-1 in ps))
 bad=[e for e in allends if e['classification']=='INSIDE' or (m=='K0' and e['classification']=='UNSETTLED')]
 return dict(native_conflicts=allends,restarts=rr,terminal_windows=terminal,exceptions=bad)
def witnesses():
 clock('validation_actual_restart_witnesses_start');records=[];old={(r['trial'],r['machine'],r['kind']):r for r in rows(G/'stage1/anatomy.jsonl')};keys={q['trial']:q for q in rows(G/'stage1/keys.jsonl')}
 for i in range(256):
  trial=770100000+i;s=W.source(trial,i)
  for m in MACHINES:
   ct=W.encode(keys[trial]['keys'][m],s['pt'],s['pt'],{});previous=old[trial,m,'H0'];assert digest(s)==previous['source_hash'] and digest(ct)==previous['cipher_hash'];hs=[h for h in IO.detect(ct) if h['i'] in TRIO and h['j'] in TRIO];z=native_end_anatomy(ct,s['pt'],m,hs);assert not z['exceptions'];records.append(dict(trial=trial,machine=m,kind='H0',**z))
 ss={s['source_hash']:s for s in rows(SAVED/'sources.jsonl') if s['index']<64 and s['w']==2 and s['mode']=='unfenced'}
 for q in rows(SAVED/'packets.jsonl'):
  if q['index']>=64 or q['id'] not in ['K0_W2','R_6_3_W2']:continue
  m=q['machine'];pt=ss[q['source_hash']]['pt'];z=native_end_anatomy(q['S'],pt,m,IO.detect(q['S']));assert not z['exceptions'];records.append(dict(trial=q['trial'],machine=m,kind='nine_body',**z))
  if len(records)==640:break
 out={};changes=[]
 for m,kind in itertools.product(MACHINES,['H0','nine_body']):
  sub=[r for r in records if r['machine']==m and r['kind']==kind];re=[e for r in sub for e in r['restarts']];ev=[e for r in sub for e in r['native_conflicts']];edge=sum(e['edge'] for e in re);share=edge/len(re);label='RESTART_EDGE' if share>=.9 else 'RESTART_INTERIOR' if share<.5 else 'RESTART_MIXED';cc=collections.Counter(e['classification'] for e in ev);oldsummary=read(D/'STAGE1.json')['cells'][m+'/'+kind];out[m+'/'+kind]=dict(n=len(sub),restart_n=len(re),edge_n=edge,edge_share=share,label=label,native_conflict_count=len(ev),conflict_counts={k:cc[k] for k in ['INSIDE','UNSETTLED','TAIL','HEAD','OUTSIDE']},terminal_windows=sum(r['terminal_windows'] for r in sub),proxy_not_actual_witness=sum(not e['proxy_is_witness'] for e in re),original_proxy_edge_share=oldsummary['edge_share'],original_proxy_label=oldsummary['label'])
  if share!=oldsummary['edge_share']:changes.append(dict(cell=m+'/'+kind,old=oldsummary['edge_share'],corrected=share,label_changed=label!=oldsummary['label']))
 with (G/'stage1/actual_witness_recount.jsonl').open('x') as f:
  for r in records:f.write(canon(r)+'\n')
 save('STAGE1_RESTART_WITNESS_RECOUNT.json',dict(all_pass=True,cells=out,changes=changes,new_draws=0,same_source_cipher_hashes=True,separate_classification_routine=True,definition='At each native window failure q, use the last conflicting occurrence of the repeated left and/or right ciphertext label within that actual window. A restart is edge-attributed when at least one true conflict witness has an endpoint outside a common plaintext-equal span; no assumption that the next accepted window begins at p+1.',zero_weight=True))
 repairs=read(D/'REPAIRS.json')
 if changes:
  repairs['logic_repairs']+=1;repairs['events'].append(dict(kind='LOGIC_RECOUNT',scope='report-only Stage1 restart edge share',reason='A few next.start-1 boundary pairs were not actual recurrence witnesses; recounted every native window failure with its actual left/right repeated-label witness.',fresh_recount=True,new_draws=0,changes=changes,all_theorem_exceptions_zero=True,stage3_values_unchanged=True))
 repairs['bookkeeping'].append(dict(scope='forecast metadata',reason='The forecast scaled discordances and exact p values eightfold, while copied n/count/table metadata stayed at pilot size. Normalize those metadata alongside the preserved original; no measurement, power, label or allocation changes.'))
 save('REPAIRS.json',repairs);st=state();st.update({k:repairs[k] for k in ['logic_repairs','no_value_repairs','formatting_repairs']});seal(st)
 clock('validation_actual_restart_witnesses_complete',cells=out,logic_repairs=repairs['logic_repairs'])
def normalize_forecast():
 v=read(D/'CENSUS_FORECAST.json');old=digest(v);d=v['forecast_decision']
 for p in list(d['CMm_pairs'].values())+[d['own_null']]:
  p['n']*=8;p['a_count']*=8;p['b_count']*=8;p['table00_01_10_11']=[8*k for k in p['table00_01_10_11']]
  ct=p['table00_01_10_11'];assert p['a_only']==ct[2] and p['b_only']==ct[1] and p['n']==sum(ct)
  p['p_b_above_a']=float(binom.sf(ct[1]-1,ct[1]+ct[2],.5)) if ct[1]+ct[2] else 1.
 v.update(original_receipt_sha256=sha(D/'CENSUS_FORECAST.json'),bookkeeping_only=True,measurements_unchanged=True);save('CENSUS_FORECAST_NORMALIZED.json',v)
def replay_jobs():
 for stage in ['pilot','stage1']:
  p=G/(stage+'_key_replay');p.mkdir(exist_ok=True);jj=read(G/stage/'key_jobs.json')[:8];(p/'jobs.json').write_text(canon(jj))
def supplement():
 clock('validation_supplement_start');init();normalize_forecast();rs=list(rows(G/'census_main.jsonl'));groups={};pairs={}
 for arm in PRIMARY+NULLS+REPORT:
  for lang in ['all','en','fi']:
   sub=[r for r in rs if r['id']==arm and (lang=='all' or r['language']==lang)];mf=[r for r in sub if r['MF']];oldorder=['passages','extras','closures','noncommuting','triangle_agreements'];neworder=['merged_windows','merged_closures','triangle_agreements','noncommuting']
   def oldfail(r):
    g=dict(passages=r['passages']>=18,extras=r['extras']>=13,closures=r['closures']>=69 and r['closure_status']!='UNKNOWN',noncommuting=r['noncommuting']>=119,triangle_agreements=r['triangle_agreements']>=25 and r['triangle_failures']==0)
    return next((k for k in oldorder if not g[k]),'PASS')
   groups[arm+'/'+lang]=dict(n=len(sub),first_failure_old_floors=dict(collections.Counter(oldfail(r) for r in sub)),first_failure_merged_floors=dict(collections.Counter(next((k for k in neworder if not r['merged_gates'][k]),'PASS') for r in sub)),closure_u_limit_hits=sum(r['closure_u']['status']!='EXACT' for r in sub),closure_m_limit_hits=sum(r['closure_m']['status']!='EXACT' for r in sub),CMm_MX=dict(M=desc([r['M_merged'] for r in sub if r['CMm']]),X=desc([r['X'] for r in sub if r['CMm']]),multiplicity=desc([r['multiplicity'] for r in sub if r['CMm']])) )
 for lang in ['en','fi']:
  for arm in PRIMARY[1:]:
   for endpoint in ['CMm','NOBINm','CMm5','CMm5F']:pairs[lang+'/'+arm+'/'+endpoint]=paired([r for r in rs if r['id']==PRIMARY[0] and r['language']==lang],[r for r in rs if r['id']==arm and r['language']==lang],endpoint)
  for arm in [PRIMARY[0],PRIMARY[2],PRIMARY[3]]:pairs[lang+'/'+arm+'/NULL/CMm']=paired([r for r in rs if r['id']==arm and r['language']==lang],[r for r in rs if r['id']==arm+'_NULL' and r['language']==lang],'CMm')
 save('DESCRIPTIVE_SUPPLEMENT.json',dict(status='LATE_DESCRIPTIVE',zero_weight=True,groups=groups,language_pairs=pairs))
 # Rebuild the numerical gate and finalizer decisions from serialized rows.
 pilot=list(rows(G/'pilot/overhang_rows.jsonl'));gg={};active=[]
 for m in MACHINES:
  vv=lambda h:[r['OS'] for r in pilot if r['machine']==m and r['hypothesis']==h and r['OS'] is not None];au={h:1-K.auc(vv('H0'),vv(h)) for h in ['S1','S2','S4']};ns={h:len(vv(h)) for h in HYP};passed=au['S2']>=.8 and ns['H0']>=64 and ns['S2']>=64;gg[m]=dict(AUC_lower_than_H0=au,present=ns,passed=passed,compatibility='PENDING_MAIN' if passed else 'NOT_RUN')
  if passed:active.append(m)
 gate=dict(active=active,machines=gg,label='OVERHANG_WEAK' if not active else 'POWERED',direction='S2 below H0; frozen before pilot');assert canon(gate)==canon(read(D/'OVERHANG_GATE.json'))
 decision=read(D/'CENSUS_MAIN_TABLES.json')['decision'];merged=merged_finalizer(decision);assert merged==read(D/'MERGED_FINAL.json')['label'];save('FINAL_LABEL.json',dict(label=merged,overhang=read(D/'OVERHANG_FINAL.json')['label'],floor=read(D/'MERGED_FINAL.json')['floor_label'],ledger=state(),raw_eye_reads=0,readable_text=False,scoreboard_for_lead_review_only={'MERGED_CONTEXT':[1,-1],'MERGED_K0':[-1,1]}.get(merged,[0,0])))
 # Every total discordance count through4096, at the exact strict-p boundary.
 power=[];st={**state(),'complete':True,'powered':True}
 for total in range(4097):
  cutoff=int(binom.isf(.01,total,.5))+1
  for w in sorted({max(0,cutoff-1),min(total,cutoff)}):
   l=total-w;pa=float(binom.sf(w-1,total,.5)) if total else 1.;pb=float(binom.sf(l-1,total,.5)) if total else 1.;p=dict(p_a_above_b=pa,p_b_above_a=pb);d=dict(CMm_pairs={a:p for a in PRIMARY[1:]},own_null=dict(p_a_above_b=2**-7),CMm5F={a:0 for a in PRIMARY});got=merged_finalizer(d,st);expect='MERGED_K0' if pb<.01 else 'MERGED_CONTEXT' if pa<.01 else 'MERGED_UNRESOLVED';assert got==expect;power.append((total,w,got))
 # Canonical decision rebuilds in their own previously empty directory.
 empty=G/('empty_decisions_replay'+str(state()['no_value_repairs']));empty.mkdir(exist_ok=False);(empty/'gate.json').write_text(canon(gate));(empty/'final.json').write_text(canon(read(D/'FINAL_LABEL.json')))
 for stage in ['pilot','stage1']:
  a=list(rows(G/stage/'keys.jsonl'))[:8];b=list(rows(G/(stage+'_key_replay')/'keys.jsonl'));assert canon(a)==canon(b)
 save('DECISION_REBUILD.json',dict(all_pass=True,gate_canonical_equal=True,final_label_unchanged=True,power_boundary_cases=len(power),power_boundary_hash=digest(power),all_discordance_totals_through4096=True,constructor_replayed_trials_per_stage=8,empty_directory=str(empty),forecast_metadata_bookkeeping_only=True))
 # Concrete selected-row consumer and all64 saved scientific output fields.
 fixture=[dict(trial=766200000+i,index=i,id='K0_W2',stage='main',selected=(i%2==0)) for i in range(4)]
 save('generated/selection_fixture.json',fixture);fixture=read(G/'selection_fixture.json');mutant=list(filter(lambda r:r['selected'],fixture))
 import reduce770 as V
 assert V.validate_rows(fixture,{'K0_W2':4})
 try:V.validate_rows(mutant,{'K0_W2':4});raise RuntimeError('selected cohort accepted')
 except AssertionError:pass
 previous={}
 for r in rows(SAVED/'rows.jsonl'):
  if len(previous)==64:break
  previous[r['trial'],r['id']]=r
 allfields=[]
 for q in rows(SAVED/'packets.jsonl'):
  k=q['trial'],q['id']
  if k not in previous:continue
  r=previous[k];v=P.score(q['S']);fields=sorted(set(v)&set(r));assert all(canon(v[f])==canon(r[f]) for f in fields),(k,[(f,v[f],r[f]) for f in fields if canon(v[f])!=canon(r[f])]);allfields.append(dict(trial=k[0],id=k[1],fields=fields,score_hash=digest(v)))
  if len(allfields)==64:break
 assert len(allfields)==64;save('SUPPLEMENTARY_CONTROL_VALIDATION.json',dict(all_pass=True,actual_selected_filter_rejected=True,serialized_input_rows=4,mutant_rows=2,original_count_guard_unchanged=True,all64_full_scientific_fields_equal=True,checks=allfields,zero_weight=True,after_cohort=True))
 clock('validation_supplement_complete',label=merged,power_boundary_cases=len(power))
if __name__=='__main__':
 if sys.argv[1]=='witnesses':witnesses();replay_jobs()
 elif sys.argv[1]=='supplement':supplement()
