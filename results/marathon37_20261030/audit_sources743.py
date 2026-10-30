from common743 import *
import subprocess
def source_summary(rows,inherited=None):
 same=[sum(r['curves']['same'][g] for r in rows) for g in range(64)];opp=[sum(r['curves']['opp'][g] for r in rows) for g in range(64)];cross=[sum(r['curves']['cross'][g] for r in rows) for g in range(64)];co=[sum(r['curves']['crossOpp'][g] for r in rows) for g in range(64)]
 bins=[(0,4),(4,8),(8,16),(16,32),(32,64)]
 return {'n':len(rows),'accepted':len(rows),'attempts':sum(r['attempts'] for r in rows),'inherited_baseline_attempts':sum(inherited[r['trial']] if inherited is not None else r.get('structural_attempts',1) for r in rows),'same_counts':same,'same_opportunities':opp,'cross_counts':cross,'cross_opportunities':co,'same_bins':[sum(same[a:b])/sum(opp[a:b]) for a,b in bins],'cross_bins':[sum(cross[a:b])/sum(co[a:b]) for a,b in bins],'cross_rate':sum(cross)/sum(co),'conditional_bits':C.qs([r['bits']['conditional_iid_uniform_bits'] for r in rows]),'equality_constraint_rank':C.qs([r['bits']['rank'] for r in rows]),'books':dict(collections.Counter(str(r['book']['id']) for r in rows))}
def run():
 clock('stage2_source_audit_before');t=time.monotonic();assert pin(P/'source743.cjs')==load(P/'CATALOG.json')['source_code'];assert load(P/'PROTOCOL.json')['menu_rule']==load(P/'PROTOCOL_STAGE1.json')['menu_rule']
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'source_audit743.cjs')],check=True,env=env())
 rr=list(stream(G/'source_audit.jsonl'));catalog=load(P/'CATALOG.json')['laws'];by={law:[r for r in rr if r['law']==law] for law in ['BASELINE']+[r['id'] for r in catalog]};inherited={r['trial']:r.get('structural_attempts',1) for r in by['BASELINE']};stats={law:source_summary(v,inherited) for law,v in by.items()};assert len({s['inherited_baseline_attempts'] for s in stats.values()})==1
 baseline=stats['BASELINE'];baseline_hash={r['trial']:r['equality_graph_hash'] for r in by['BASELINE']};eligible=[];law_results={}
 for c in catalog:
  law=c['id'];v=by[law];s=stats[law];s['duplicate_baseline_blocks']=sum(r['equality_graph_hash']==baseline_hash[r['trial']] for r in v)
  s['status']='DUPLICATE' if s['duplicate_baseline_blocks']==64 else 'ILLEGAL_SOURCE' if s['accepted']*20000<s['attempts'] else 'LEGAL'
  s['same_early_eligible']=s['same_bins'][0]<=baseline['same_bins'][0];s['cross_gain']=s['cross_rate']-baseline['cross_rate'];s['early_late_ratio']=s['same_bins'][0]/s['same_bins'][1] if s['same_bins'][1] else 'INF'
  s['prediction_checks']={'same1_4_not_higher':s['same_bins'][0]<=baseline['same_bins'][0],'same5_8_gt1_4':s['same_bins'][1]>s['same_bins'][0] if c['prediction']['same_5_8']=='higher than1_4' else None,'cross_gain_direction':s['cross_gain']<0 if c['prediction']['cross_1_64']=='lower than baseline' else s['cross_gain']>0}
  s['misses']=[k for k,val in s['prediction_checks'].items() if val is False];law_results[law]=s
  if s['status']=='LEGAL' and s['same_early_eligible']:eligible.append(law)
 eligible.sort(key=lambda law:(-stats[law]['cross_gain'],stats[law]['early_late_ratio'],[x['id'] for x in catalog].index(law)))
 selected=eligible[:3];cells=[law+'__'+machine for law in selected for machine in ('K0','IRREG_R6_3')]
 # Different actual equality graphs are checked against each other as well as baseline.
 duplicates=[]
 for i,a in enumerate(by):
  for b in list(by)[i+1:]:
   if all(x['equality_graph_hash']==y['equality_graph_hash'] for x,y in zip(by[a],by[b])):duplicates.append([a,b])
 assert not duplicates,'Identical law equality graphs require duplicate disposition'
 save('SOURCE_AUDIT.json',{'status':'PASS','cipher_calls':0,'TC_codec_replaced_with_throwing_trap':True,'blocks_per_law':64,'blocks':len(rr),'baseline':baseline,'laws':law_results,'identical_whole_law_graphs':duplicates,'source_packets_pin':pin(G/'source_audit.jsonl'),'seconds':time.monotonic()-t})
 save('MENU.json',{'status':'SELECTED' if selected else 'NO_ELIGIBLE_ARM','laws':selected,'cells':cells,'ranking':eligible,'rule':load(P/'PROTOCOL.json')['menu_rule'],'post_hoc':True,'curves_are_not_kills':True,'selected_by_exact_mask':False})
 lines=['|Law|Legal / attempts|Same1-4|Same5-8|Cross gain|Prediction misses|Menu|','|---|---|---:|---:|---:|---|---|']
 for law,s in [('BASELINE',baseline)]+list(law_results.items()):lines.append('|'+ '|'.join(map(str,[law,str(s['accepted'])+'/'+str(s['attempts']),f"{s['same_bins'][0]:.6f}",f"{s['same_bins'][1]:.6f}",f"{s.get('cross_gain',0):+.6f}",','.join(s.get('misses',[])) or 'none',law in selected]))+'|')
 (P/'SOURCE_AUDIT.md').write_text('\n'.join(lines)+'\n');seal('STAGE2_FREEZE.json',extra=[P/'SOURCE_AUDIT.json']);clock('stage2_source_audit_checkpoint');assert time.monotonic()-t<=2400
 print(json.dumps({'selected':selected,'all':{k:{f:s.get(f) for f in ('same_bins','cross_gain','misses')} for k,s in stats.items()}}))
if __name__=='__main__':run()
