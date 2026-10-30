"""Repaired prospective power, spent descriptive selection, fresh confirmation."""
from study621 import *
from pilot621 import criticals
import numpy as np
from scipy.stats import binom

def full_power(rate):
 n=512;threshold=56;cuts=criticals(n)
 def conditional(a,p):
  x=np.arange(a+1)[:,None];y=np.arange(n-a+1)[None,:];w=a-x
  accept=(w>=cuts[w+y])&(w>y)
  return float(np.sum(binom.pmf(x,a,p)*binom.pmf(y,n-a,p)*accept))
 terms=[float(binom.pmf(a,n,rate))*conditional(a,2/128)*conditional(a,1/128) for a in range(threshold,n+1)]
 corners=math.fsum(terms)
 # JA/512 >= JK/512-.05 iff JK <= JA+25. All joint draws
 # independent of corner draws and of the other arm's joint draws.
 js=np.arange(n+1);joint=float(np.sum(binom.pmf(js,n,51/128)*binom.cdf(np.minimum(n,js+25),n,51/128)))
 whole=corners*joint
 return dict(n=n,threshold=threshold,arm_corner_rate=rate,K0_corner_rate=2/128,null_corner_rate=1/128,arm_and_K0_joint_rate=51/128,corner_rule_power=corners,joint_condition_power=joint,whole_rule_power=whole,count_only_power=float(binom.sf(55,n,rate)),meets_80_percent=whole>=.8,method='Exact finite binomial summation with integer McNemar rejection cutoffs; conditional independence of K0/null corners given shared arm count; independent Bin(512,51/128) arm/K0 joints and independent corner/joint draws; double precision probabilities. Joint condition JK-JA<=25; no extra interval conjunction.')

def stage2():
 clock('stage2_before');checkseal('FREEZE.json')
 qs,rs,elapsed=generate('instrument',16,632100000,CELLS)
 by={(r['id'],r['trial']):r for r in rs};ts=balanced(632100000,16)
 vals=lambda c,f:[by[c,t][f] for t in ts]
 tests={'dose_S2':T.exact_flip(vals('R_2_0','S2'),vals('R_41_0','S2')),'K0_null_noncommutation':T.exact_flip(vals('K0','noncommuting'),vals('K0_NULL','noncommuting'))}
 passed=all(v['exact_two_sided_p']<=.05 for v in tests.values())
 save('INSTRUMENT.json',dict(status='PASS' if passed else 'UNPOWERED',tests=tests,n=16,languages={'en':8,'fi':8},floors_aggregated=False,excluded_from_selection_and_confirmation=True))
 if not passed:
  save('VERDICT.json',dict(verdict='UNPOWERED',reason='Fresh instrument failed',weights={},readable_unknown_text=False,gate_credit=0));clock('stage2_instrument_stop');return
 del qs,rs,by
 clock('stage2_power_before_selection')
 powers=[full_power(q/64) for q in (9,8,7)]
 power=powers[0]['meets_80_percent'];save('POWER.json',dict(status='POWERED' if power else 'SELECTION_ONLY_IF_ELIGIBLE',binding=powers[0],report_only=powers[1:],required_power=.8,selection_runs_regardless=True,calculated_before_selection=True))
 remaining=clock('stage2_forecast');cells=CELLS[:];pruned=[]
 per=elapsed/(16*2*(len(REFS)+len(CELLS)))
 forecast=lambda:2*per*(128*2*(len(REFS)+len(cells))+(512*2*4 if power else 0))
 for drop in ([c for c in CELLS if c.endswith('_3')],[c for c in CELLS if c.split('_')[1]=='6'],[c for c in CELLS if c.split('_')[1]=='32']):
  if forecast()<=remaining:break
  cells=[c for c in cells if c not in drop];pruned+=drop
 save('RUNTIME.json',dict(instrument_elapsed_seconds=elapsed,instrument_packets=1088,doubled_forecast_seconds=forecast(),remaining_research_seconds=remaining,reduced_cells=pruned,cells=cells,runtime_fits=forecast()<=remaining,confirmation_nulls_conservatively_overcounted=True))
 assert forecast()<=remaining,'Time limit: frozen pruning still cannot fit'
 save('STAGE2.json',dict(status='PASS',instrument_pass=True,confirmation_power_pass=power,selection_cells=cells,confirmation_n=512))
 clock('stage2_checkpoint')

def supplement(rs,z):
 out={};by={(r['id'],r['trial']):r for r in rs}
 for i,c in enumerate(ORDER):
  if c not in z:continue
  vs=[r for r in rs if r['id']==c];ts=[r['trial'] for r in vs]
  loss=[by['K0',t]['passages']-by[c,t]['passages'] for t in ts]
  corners={str(th):sum(all(r['hits'][f] for f in T.FLOORS if f!='triangle_agreements') and r['triangle_agreements']>=th and r['triangle_failures']==0 and 45<=r['S2']<=95 and r['occupancy_1_4']<=6/144 and r['occupancy_5_8']>=8/144 for r in vs) for th in (23,25,27)}
  out[c]=dict(triangle_support_median=statistics.median(r['triangle_agreements'] for r in vs),corners_by_triangle_threshold_report_only=corners,passage_loss_against_K0=T.paired_estimate(loss,632700000+i),floor_hit_rates={f:z[c]['floor_hits'][f]/len(vs) for f in T.FLOORS},offset_floor_report_only=dict(hits=sum(r['max_offsets']>=4 for r in vs),median=statistics.median(r['max_offsets'] for r in vs)),E1W1_mask_rates_report_only=[v/len(vs) for v in z[c]['E1W1_mask_equal_counts']])
 return out

def all_tables(stage,rs,n):
 z=aggregate(stage,rs,n)
 # Separate language files keep committed receipts individually compact.
 languages=json.loads((D/(stage.upper()+'_LANGUAGES.json')).read_text())
 (D/(stage.upper()+'_LANGUAGES.json')).unlink()
 for lang in ('en','fi'):save(stage.upper()+'_'+lang.upper()+'.json',languages[lang])
 extra=supplement(rs,z);save(stage.upper()+'_EXTRA.json',extra)
 for lang in ('en','fi'):save(stage.upper()+'_'+lang.upper()+'_EXTRA.json',supplement([r for r in rs if r['language']==lang],languages[lang]))
 # All requested metrics are visible in a deterministic extended Markdown table.
 def extended(zz,ee):
  lines=['|Cell|Binding floor|Floor medians P/X/C/NC/T|Exact corner 95%|Occ17–32/33–64|Rise / first H|Flat all/b/bc|Triangle / distinct long|Passage loss K0|13run / E1W1run|Corners T23/25/27|','|---|---|---|---|---|---|---|---|---|---|---|']
  for c in ORDER:
   if c not in zz:continue
   v=zz[c];e=ee[c];f=lambda a:'undefined' if a is None else f'{a:.5g}' if isinstance(a,float) else str(a)
   lines.append('|'+ '|'.join([c,','.join(v['binding_floors']),'/'.join(f(v['floor_medians'][x]) for x in T.FLOORS),'/'.join(f(x) for x in v['corner_exact95']),'/'.join(f(v['occupancy_'+s]) for s in T.BINS[3:]),f(v['rise_ratio'])+' / '+f(v['first_event_H']),'/'.join(f(v[x]) for x in ('flatness','b','bc')),f(e['triangle_support_median'])+' / '+f(e.get('distinct_label_support_long_median')),f(e['passage_loss_against_K0']['mean_difference']),f(v['run13_rate'])+' / '+f(v['E1W1_run13_rate']),'/'.join(str(e['corners_by_triangle_threshold_report_only'][str(t)]) for t in (23,25,27))])+'|')
  return '\n'.join(lines)+'\n'
 # Distinct support is gathered directly from saved canonical passage rows,
 # including every overlap with the frozen detector's length>=24 definition.
 supports=collections.defaultdict(list);bylang=collections.defaultdict(lambda:collections.defaultdict(list))
 for p in T.rows(G/stage/'packets.jsonl'):
  values=[h['distinct'] for h in p['H'] if h['length']>=24]
  supports[p['id']]+=values;bylang[p['language']][p['id']]+=values
 for c in z:extra[c]['distinct_label_support_long_median']=T.S.median(supports[c]);extra[c]['long_overlaps']=len(supports[c])
 save(stage.upper()+'_EXTRA.json',extra)
 (D/(stage.upper()+'_EXTENDED_TABLE.md')).write_text(extended(z,extra))
 for lang in ('en','fi'):
  ee=json.loads((D/(stage.upper()+'_'+lang.upper()+'_EXTRA.json')).read_text())
  for c in ee:ee[c]['distinct_label_support_long_median']=T.S.median(bylang[lang][c]);ee[c]['long_overlaps']=len(bylang[lang][c])
  save(stage.upper()+'_'+lang.upper()+'_EXTRA.json',ee)
  (D/(stage.upper()+'_'+lang.upper()+'_EXTENDED_TABLE.md')).write_text(extended(languages[lang],ee))
 return z

def curves(rs,z,cells):
 by={(r['id'],r['trial']):r for r in rs};ts=sorted({r['trial'] for r in rs});rng=np.random.default_rng(632600000)
 en=np.array([i for i,t in enumerate(ts) if by['K0',t]['language']=='en']);fi=np.array([i for i,t in enumerate(ts) if by['K0',t]['language']=='fi'])
 idx=np.concatenate([rng.choice(en,(10000,len(en))),rng.choice(fi,(10000,len(fi)))],axis=1)
 result={}
 for d in (0,2,3):
  cs=[c for c in cells if c.startswith('R_') and c.endswith('_'+str(d))];ks=[int(c.split('_')[1]) for c in cs]
  if not cs:result[str(d)]={'status':'RUNTIME_PRUNED'};continue
  X=np.array([[by[c,t]['S2'] for c in cs] for t in ts],float);med=np.median(X,axis=0);bm=np.median(X[idx],axis=1)
  crossings={}
  for level in (95,45):
   crossed=med<=level if level==95 else med<level;boot=bm<=level if level==95 else bm<level
   vals=np.array([ks[int(np.argmax(row))] if row.any() else np.inf for row in boot]);finite=vals[np.isfinite(vals)]
   # Extended-real grid quantiles: retain a beyond-grid upper limit honestly.
   ordered=np.sort(vals);q=[ordered[int(p*(len(vals)-1))] for p in (.025,.975)]
   crossings[str(level)]=dict(first_grid_k=ks[int(np.argmax(crossed))] if crossed.any() else None,paired_bootstrap95_grid=[float(v) if np.isfinite(v) else 'beyond_grid' for v in q],beyond_grid_resamples=int((~np.isfinite(vals)).sum()))
  metrics={}
  for field in ('S2','occupancy_1_4','occupancy_5_8'):
   a=np.array([[by[c,t][field] for c in cs] for t in ts],float);diff=a-a[:,[0]];bootmean=diff[idx].mean(axis=1)
   metrics[field]=[dict(cell=c,median=z[c][field],mean_paired_change_from_lowest_dose=float(diff[:,j].mean()),paired_bootstrap95=[float(x) for x in np.quantile(bootmean[:,j],[.025,.975])]) for j,c in enumerate(cs)]
  result[str(d)]=dict(crossings=crossings,paired_curves=metrics,directional_prediction='lower S2 and both occupancy bins with possible local reversals',endpoint_directions_match=all(metrics[f][-1]['mean_paired_change_from_lowest_dose']<0 for f in metrics),local_median_reversals={f:[ks[j] for j in range(1,len(ks)) if metrics[f][j]['median']>metrics[f][j-1]['median']] for f in metrics})
 save('DOSE_CURVES.json',dict(method='10000 paired whole-group bootstrap samples, separately resampling 64 EN and64 FI; same sampled groups at every dose/delay; crossings reported on frozen grid,45 crossing is strict below because45 remains eligible',seed=632600000,delays=result,theory_unchanged=True,stationary_proxy_report_only='enters at32 and below45 at41; frozen theory explicitly does not predict edited-prose crossing'))

def selection():
 clock('stage3_before');checkseal('FREEZE.json');s2=json.loads((D/'STAGE2.json').read_text());cells=s2['selection_cells']
 qs,rs,elapsed=generate('selection',128,632200000,cells);del qs
 z=all_tables('selection',rs,128);chosen=select(z);curves(rs,z,cells)
 reasons={c:dict(joints_exclude=z[c]['joint_rate']<z['K0']['joint_rate']-.05,S2_excludes=not 45<=z[c]['S2']<=95,doubles_exclude=bool(z[c]['doubles']),joints=z[c]['joint_rate'],S2=z[c]['S2']) for c in cells}
 frontier=[dict(cell=c,S2=z[c]['S2'],joint_rate=z[c]['joint_rate'],corners=z[c]['corner_count']) for c in cells if not any(z[b]['S2']<=z[c]['S2'] and z[b]['joint_rate']>=z[c]['joint_rate'] and (z[b]['S2']<z[c]['S2'] or z[b]['joint_rate']>z[c]['joint_rate']) for b in cells)]
 save('SELECTION.json',dict(status='COMPLETE_SPENT',n=128,**chosen,exclusions=reasons,frontier=frontier,K0_point=dict(S2=z['K0']['S2'],joint_rate=z['K0']['joint_rate'],corners=z['K0']['corner_count']),no_confirmatory_tests_on_selection=True))
 clock('stage3_checkpoint')
 if not chosen['selected'] or not s2['confirmation_power_pass']:
  verdict='NO_ELIGIBLE_CELL' if not chosen['selected'] else 'SELECTION_ONLY'
  save('CONFIRMATION.json',dict(status='NOT_RUN',reason=verdict));save('VERDICT.json',dict(verdict=verdict,weights={},selected=chosen['selected'],readable_unknown_text=False,gate_credit=0));return
 c=chosen['selected'];del rs,z
 clock('stage4_before');qs,rs,elapsed=generate('confirmation',512,632300000,[c]);del qs
 z=all_tables('confirmation',rs,512);v=finish(rs,z,c)
 if v['verdict']=='FLOORS_KEPT_NO_ONSET':
  v['blocking_occupancy_gates']=[label for label,fail in [('1-4',z[c]['occupancy_1_4']>6/144),('5-8',z[c]['occupancy_5_8']<8/144)] if fail]
  by={(r['id'],r['trial']):r for r in rs};ts=sorted(t for id,t in by if id==c)
  v['paired_rise_vs_K0']=T.paired_estimate([by[c,t]['occupancy_5_8']-by[c,t]['occupancy_1_4']-by['K0',t]['occupancy_5_8']+by['K0',t]['occupancy_1_4'] for t in ts],632800000)
 save('CONFIRMATION.json',dict(status='COMPLETE',n=512,**v));v.update(readable_unknown_text=False,gate_credit=0,not_a_solver_result=True);save('VERDICT.json',v);clock('stage4_checkpoint')

if __name__=='__main__':
 if sys.argv[1]=='stage2':stage2()
 elif sys.argv[1]=='selection':selection()
