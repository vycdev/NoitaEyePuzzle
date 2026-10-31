from base778 import *
import reduce778 as V
from cohort778 import load
def allrows():
 rs=load('main')
 for slot in range(2):rs.extend(rows(G/'report'/f'part{slot}'/'rows.jsonl'))
 return rs
def expected():
 a=read(D/'MAIN_ALLOCATION.json');z={k:a['n']for k in PRIMARY}
 if a['small']:z.update(R63_BX=a['small'],R63_W2=a['small'])
 if a['fence']:z['R63_F1_BX']=a['fence']
 return z
def final():
 clock('stage4_final_before');rs=allrows();exp=expected();assert dict(collections.Counter(r['id']for r in rs))==exp,'row count before reduction'
 entries=[r for k in range(2)for r in read(G/'main'/f'part{k}'/'ADMITTED.json')];by={r['trial']:r for r in entries};assert len(by)==len(entries);assert sorted(r['ordinal']for r in entries)==list(range(len(entries)))
 for a,n in exp.items():
  aa=[r for r in rs if r['id']==a];assert{r['trial']for r in aa}=={r['trial']for r in entries if r['ordinal']<n},a;assert collections.Counter(r['language']for r in aa)==dict(en=n//2,fi=n//2)
 s=state();s['complete']=exp['R63_W1_BX']>=4096;s['powered']=read(D/'POWER.json')['powered'];s['instrument']=read(D/'INSTRUMENT.json')['passed']
 s['controls_done']=all(c['status']=='DONE'and(D/c['receipt']).exists()for c in read(D/'CONTROL_CHECKLIST.json')['controls'])
 frozen=read(D/'SCIENCE_FREEZE.json');changed=[name for name,h in frozen['code'].items()if sha(D/name)!=h]
 allowed={e['file']:e['after']for e in s.get('postcohort_no_value',[])if e.get('file')}
 assert all(name in allowed and sha(D/name)==allowed[name]for name in changed),changed
 drops=[r for k in range(2)for r in rows(G/'main'/f'part{k}'/'dropped.jsonl')];filters={}
 for a,n in exp.items():
  for lang in ['all','en','fi']:
   present=[r for r in entries if r['ordinal']<n and(lang=='all'or(r['index']%2==0)==(lang=='en'))];failed=[r for r in drops if r['ordinal']<n and(lang=='all'or(r['index']%2==0)==(lang=='en'))];denom=len(present)+len(failed)
   filters[a+'/'+lang]=dict(admitted=len(present),dropped=len(failed),attempted=denom,drop_share=len(failed)/denom,exact95=interval(len(failed),denom),causes=dict(collections.Counter(f['arm']for r in failed for f in r['failures'])))
 s['source_failed']=any(filters[a+'/all']['drop_share']>.02 for a in PRIMARY);s['no_value_failed']=False
 # This state is measured from the sealed roster, not a fixture's complete default.
 s['measured_roster_hash']=digest(entries);s['postcohort_measurement_repairs']=[];s['no_value_draws_by_cell']={a:0 for a in exp};seal(s)
 z=V.tables(rs,'main',exp,set(by));label=V.finalizer(z['decision']);(D/'MAIN_TABLES.json').write_text(canon(z)+'\n');(D/'MAIN_TABLES.md').write_text(V.renderer(z,label))
 save('FINAL_LABEL.json',dict(label=label,rebuild=read(D/'REBUILD.json')['label'],power_gate=read(D/'POWER.json')['gate'],measured_control_state_hash=sha(D/'CONTROL_LEDGER.json'),rule='No scoreboard move by executor; lead review only. UNPOWERED carries zero score weight.'))
 save('SOURCE_FILTER_TABLES.json',dict(cells=filters,main_dropped=len(drops),pilot_dropped=sum(read(G/'pilot'/f'part{k}'/'TIMING.json')['dropped']for k in range(2)),all_cells_drop_together=True,no_value_draws={a:0 for a in exp}))
 corners={}
 for a in exp:
  for lang in ['all','en','fi']:
   vv=[r for r in rs if r['id']==a and(lang=='all'or r['language']==lang)];cc=[r for r in vv if r['CMm5']];cell=dict(n=len(vv),corners=len(cc),first_failure_CMm5=dict(collections.Counter(r['first_failed_merged']if not r['CMm']else'largest_le5'if r['largest']>5 else'PASS'for r in vv)))
   for name,targets in [('bins',REF.V.EYE_RAW),('event_bins',REF.V.EYE_EVENT),('rank_bins',REF.V.EYE_RANK)]:
    cell[name]=[dict(Eye=x,within_corners_midrank=(sum(r[name][k]<x for r in cc)+.5*sum(r[name][k]==x for r in cc))/len(cc)if cc else None,corner_values=describe([r[name][k]for r in cc]))for k,x in enumerate(targets)]
   hs={1:664,2:41,3:17,4:35,5:18};cell['histogram_size_midrank']={}
   for size in sorted({1,2,3,4,5}|{k for r in vv for k in r['component_sizes']}):
    target=hs.get(size,0);values=[1027-r['R']if size==1 else r['component_sizes'].count(size)for r in vv];cv=[1027-r['R']if size==1 else r['component_sizes'].count(size)for r in cc]
    cell['histogram_size_midrank'][str(size)]=dict(Eye=target,all_midrank=(sum(x<target for x in values)+.5*sum(x==target for x in values))/len(values),within_corners_midrank=(sum(x<target for x in cv)+.5*sum(x==target for x in cv))/len(cv)if cv else None)
   corners[a+'/'+lang]=cell
 save('CORNER_MIDRANKS.json',dict(classification='LATE_DESCRIPTIVE',weight=0,cells=corners,primary_tables_unchanged=True))
 save('COHORT_COUNTS.json',dict(expected=exp,actual=dict(collections.Counter(r['id']for r in rs)),all_first_accepted_subsets=True,main_admitted=len(entries),main_dropped=len(drops)))
 checkpoint('stage4_complete',label=label,counts=exp,dropped=len(drops));return dict(label=label,counts=exp,dropped=len(drops))
def rebuild():
 clock('validation_rebuild_before');empty=G/'empty_rebuild';empty.mkdir(parents=True,exist_ok=True);assert not any(empty.iterdir())
 rs=allrows();exp=expected();assert dict(collections.Counter(r['id']for r in rs))==exp
 for n in ['CONTROL_LEDGER.json','CONTROL_LEDGER.sha256']:(empty/n).write_bytes((D/n).read_bytes())
 z=V.tables(rs,'main',exp);assert canon(z)==canon(read(D/'MAIN_TABLES.json'));label=V.finalizer(z['decision'],empty);assert label==read(D/'FINAL_LABEL.json')['label'];render=V.renderer(z,label);assert render==(D/'MAIN_TABLES.md').read_text();save('MAIN_TABLES.json',z,empty);(empty/'MAIN_TABLES.md').write_text(render)
 pilot=load('pilot');pex=dict(R63_W1_BX=256,K0_W1=256,K0_F1=256,R63_W1_BX_NULL=64,R63_W2=256);assert dict(collections.Counter(r['id']for r in pilot))==pex
 pz=V.tables(pilot,'pilot',pex);assert canon(pz)==canon(read(D/'PILOT_TABLES.json'));save('PILOT_TABLES.json',pz,empty)
 av,bv=V.join(pilot,'K0_W1','R63_W2');inst=dict(K0_RUN5_over_R63W2=paired([r['RUN5']for r in av],[r['RUN5']for r in bv]),R63W2_bin1_over_K0=paired([r['gates']['bin1']for r in bv],[r['gates']['bin1']for r in av]));inst['passed']=all(p['p_R']<.01 for p in inst.values());inst['zero_doubles']=all(r['doubles']==0 for r in pilot);assert canon(inst)==canon(read(D/'INSTRUMENT.json'));save('INSTRUMENT.json',inst,empty)
 # Rehearse final labels again on independent serialized fixtures in empty storage.
 from pre778 import fixture,ledger,seal_at
 labels=[];states={'FAILED_CONTROL':dict(failed_control=True),'INCOMPLETE':dict(complete=False),'NO_SOURCE':dict(source_failed=True),'INSTRUMENT_WEAK':dict(instrument=False),'UNPOWERED':dict(powered=False)}
 for name in V.LABELS:
  f=empty/name;f.mkdir();rr=fixture(name);save('rows.json',rr,f);rr=read(f/'rows.json');ee=dict(collections.Counter(r['id']for r in rr));assert sum(ee.values())==256
  seal_at(ledger(**states.get(name,{})),f);zz=V.tables(rr,'fixture',ee);assert V.finalizer(zz['decision'],f)==name;labels.append(dict(label=name,rows=len(rr),row_hash=digest(rr),table_hash=digest(zz),render_hash=digest(V.renderer(zz,name))))
 assert canon(labels)==canon(read(D/'FINALIZER_REHEARSAL.json')['fixtures'])
 save('EMPTY_REBUILD.json',dict(all_equal=True,input_counts_asserted_first=True,main_table_hash=digest(z),pilot_table_hash=digest(pz),renderer=True,instrument=True,all_label_fixtures=True,labels=labels));checkpoint('validation_rebuild',all_equal=True);return dict(all_equal=True)
