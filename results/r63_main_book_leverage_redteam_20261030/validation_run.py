import census as c,validate as v,collections,json,time,datetime
c.stamp('validation_before');start=time.monotonic();rows=json.loads((c.G/'rows.json').read_text());tab=json.loads((c.G/'census/tables.json').read_text());assert v.rational_audit(rows,tab)
tids,ps=c.load();saved={(r['trial'],r['id']):r for r in rows};pil=json.load(open(c.D/'PILOT.json'));chosen=pil['slow_blocks_preselected'];assert len(chosen)==len(set(chosen))==16 and len({t%9 for t in chosen})==9 and sum(t%9<3 for t in chosen)==8
checked=[]
for i,t in enumerate(chosen):
 for arm in c.ARMS:
  p=ps[t,arm];H=c.discover(p['S']);assert H==p['H'];g=v.graph2(p['S'],H);r=saved[t,arm]
  for name,value in g.items():assert r[name]==value,(t,arm,name)
  hit,opp=c.lags2(p['S']);assert (hit,opp)==(r['lag_hits'],r['lag_opportunities'])
  if arm=='R_6_3_NULL':c.nullcheck(p,ps[t,'R_6_3'])
  else:c.physical(p)
  checked.append([t,arm])
 print('literal blocks',i+1,flush=True)
c.stamp('validation_literal_checkpoint')
replay=[json.loads(x) for x in open(c.G/'factory_rerun/replay.jsonl')];assert len(replay)==24
for p in replay:
 key=p['trial'],p['id'];assert p==ps[key] and c.measure(p)==saved[key]
assert len({p['trial'] for p in replay})==8
c.stamp('validation_regeneration_checkpoint')
# Compare producer measurements only after the independent rows, table and bootstrap were persisted.
diffs=[];seen=0
fields=[('J5','joint'),('C5','group_corner'),('S2','S2'),('lag_hits','lag_counts'),('lag_opportunities','opportunities'),('passages','passages'),('extras','extras'),('closures','closures'),('closure_status','closure_status'),('noncommuting','noncommuting'),('triangle_agreements','triangle_agreements'),('triangle_failures','triangle_failures'),('max_offsets','max_offsets')]
for line in open(c.ROOT/'generated/main/rows.jsonl'):
 z=json.loads(line);key=z['trial'],z['id']
 if key not in saved:continue
 seen+=1;r=saved[key]
 for a,b in fields:
  if r[a]!=z[b]:diffs.append([key,a,r[a],z[b]])
assert seen==12288
composition=json.load(open(c.D/'COMPOSITION.json'))
for arm in c.ARMS:
 rs=[r for r in rows if r['id']==arm];o=composition[arm];o['early8_return_hits_sum']=o.pop('E8_sum');vals=[sum(r['lag_hits'][:8])/r['S2'] for r in rs if r['S2']];o['E8_mean']=sum(vals)/len(vals);o['E8_range']=[min(vals),max(vals)];o['E8_denominator']=len(vals)
c.put(c.D/'COMPOSITION.json',composition)
actual={a:{k:sum(r[k] is True for r in rows if r['id']==a) for k in ('J5','C5')} for a in c.ARMS};expected={'R_6_3':{'J5':2244,'C5':758},'K0':{'J5':1974,'C5':128},'R_6_3_NULL':{'J5':2691,'C5':36}}
receipt={'status':'PASS' if not diffs and actual==expected else 'DISCREPANCIES','aggregate_expected':expected,'aggregate_recount':actual,'field_comparison_carriers':seen,'discrepancy_count':len(diffs),'discrepancies':diffs[:100],'all_carrier_full_separate_graph_and_lags':12288,'slow_distinct_blocks':chosen,'slow_packets':checked,'books':9,'languages':{'en':8,'fi':8},'physical_originals':32,'physical_nulls':16,'regeneration_distinct_blocks':pil['regeneration_blocks'],'regeneration_packets_exact':24,'regeneration_rows_exact':24,'independent_rational_full_and_deletions':True,'elapsed_seconds':time.monotonic()-start}
c.put(c.D/'VALIDATION.json',receipt);c.stamp('validation_checkpoint');print('validation',receipt['status'],'discrepancies',len(diffs),flush=True);assert receipt['status']=='PASS'
