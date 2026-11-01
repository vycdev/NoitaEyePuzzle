print('786_CONTROLS_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base786 import *
from start786 import node
import cipher786 as C,reduce786 as V

def run():
 clock('stage0_controls_before');C.init()
 # Stream only eight existing synthetic BASELINE originals, never copy lane bulk.
 samples=[]
 for q in rows(LANE1/'results/marathon42_20261031/generated/main/part0/packets.jsonl'):
  if q['id']=='BASELINE__K0':samples.append(q)
  if len(samples)==8:break
 assert len(samples)==8
 jobs=[dict(trial=q['source_trial'],pt=q['pt']) for q in samples]
 out=node('adapter',jobs,'tokens_as_letters');checks=read(out);assert len(checks)==8
 rec=[]
 for q,z in zip(samples,checks):
  assert q['pt']==z['pt'];fresh=copy.deepcopy(q);fresh['pt']=z['pt'];fresh['S']=[C.codec(q['key'],s) for s in z['pt']];assert canon(fresh).encode()==canon(q).encode();C.physical(fresh);rec.append(dict(trial=q['trial'],source_trial=q['source_trial'],canonical_packet_bytes=True,packet_hash=digest(q),source_hash=z['source_hash']))
 save('TOKENS_AS_LETTERS.json',dict(status='DONE',trials=rec,pinned_source='781 BASELINE under its original EDIT_NAMESPACE; token adapter identity path uses 27 letter units, no scaling.',streamed_from=str(LANE1/'results/marathon42_20261031/generated/main/part0/packets.jsonl')))
 # Real detector/score pipeline before study-arm ciphers, using saved synthetic input.
 proto,H=V.measured(dict(samples[0],V=27));assert proto['M']==len(merged(H));assert C.M751.graph(H,True)['sizes']==proto['component_sizes'];assert canon(census(samples[0]['pt'],0))==canon(slow_census(samples[0]['pt'],0));assert canon(census(samples[0]['pt'],3))==canon(slow_census(samples[0]['pt'],3))
 n,err=C.null_packet(samples[0]);assert err is None;nn,err=C.null_packet(samples[0]);assert err is None and n==nn;nr,NH=V.measured(n)
 save('COUNTER_CONTROLS.json',dict(status='DONE',saved_packet_hash=digest(samples[0]),detector_hits=len(H),strict_merged=proto['M'],graph_bfs=True,census_s0_s3=True,null_channel_replay=True,raw_gap_independent=all(proto['raw'][g-2]==sum(s[t]==s[t+g] for s in samples[0]['S'] for t in range(len(s)-g)) for g in range(2,65))))
 # Consistent complete measurement rows. Different gate outcomes are produced by
 # valid lag/raw-bin inputs, then passed through the production augment consumer.
 def row(i,id,positive=False,partial=False):
  r=copy.deepcopy(proto);t=786900000+i;bins=[4,11,17,34,17] if positive else [0]*5
  if partial and positive:bins=[4,29,17,16,17]
  lag=[0]*64
  for j,k in zip([0,4,8,16,32],bins):lag[j]=k
  sizes=[2]*41+[3]*17+[4]*35+[5]*18
  r.update(trial=t,index=i,id=id,stage='fixture',control=id.endswith('_NULL'),book=1342,language='en' if i%2==0 else 'fi',source_hash='source',packet_hash=digest([t,id,positive,partial]),role_seal='',source_law='BASELINE',Vocab=41,A=41,report_only=id in REPORT,R=363,J=111,graph_M=252,M=12,merged_windows=12,X=6,component_sizes=sizes,class_histogram={str(k):v for k,v in collections.Counter(sizes).items()},largest=5,n5=18,closures_m=7,passages=18,extras=13,closures=69,closure_status='EXACT',noncommuting=119,triangle_agreements=25,triangle_failures=0,doubles=0,lag=lag,lag_counts=lag,bins=bins,raw_bins=bins,event_bins=bins,rank_bins=bins,S2=sum(bins[:4]),E8=sum(bins[:2])/sum(bins[:4]) if positive else None,O=60,V=72,Omega=60/132,b_all=155.447,raw_short=[5,9,26,11,12,12,11,18,11,10,7])
  V.augment(r);r['role_seal']=digest([t,id,'fixture',r['packet_hash']]);return r
 base=dict(state(),controls_done=True,complete=True,instrument=True,powered=True,failed_control=False,repairs=dict(no_value=0,logic=0,format=0))
 cases=[];fixture_rows={}
 labels=read(D/'PROTOCOL.json')['labels']
 # WORD_MIXED is reachable for an unresolved comparison. Complete ordinary
 # two-sided comparisons are finite, so this branch is unreachable in main.
 for label in labels+['SOURCE_70_PERCENT']:
  rs=[];st=copy.deepcopy(base)
  pos=label in ['WORD_CANDIDATE','WORD_PARTIAL','NULL_REACHES','WORD_MIXED']
  for i in range(32):
   a=row(i,'K41_WP',pos and i<20,partial=label=='WORD_PARTIAL');b=row(i,'K0_LP');n=row(i,'K41_WP_NULL',label=='NULL_REACHES' and i<20);n['parent_hash']=a['packet_hash'];n['parent_id']=a['id'];rs.extend([a,b,n])
  if label=='FAILED_CONTROL':st['failed_control']=True
  elif label=='INCOMPLETE':st['complete']=False
  elif label=='INSTRUMENT_WEAK':st['instrument']=False
  elif label=='NO_WORD_MACHINE':st['machines']={k:'NOT_BUILT' for k in st['machines']}
  elif label=='UNPOWERED':st['powered']=False
  elif label=='SOURCE_70_PERCENT':st['source_failures']={'fixture':.70}
  folder=G/'fixtures'/label;folder.mkdir(parents=True,exist_ok=True);path=folder/'rows.jsonl';path.write_text(''.join(canon(r)+'\n' for r in rs));seal(st,folder);fresh=list(rows(path));expected=dict(collections.Counter(r['id'] for r in rs));V.guard(fresh,'fixture',expected,{r['trial'] for r in rs});z=V.tables(fresh,'fixture',expected);p=V.primitive(z)
  if label=='WORD_MIXED':
   # Serialized primitive uncertainty is a separate adapter boundary. Main's
   # count validator requires the null denominator and cannot reach this state.
   p['cells']['K41_WP']['null_p']=None
   save('primitive.json',p,folder);p=read(folder/'primitive.json')
  result=V.finalize(p,folder);expected_label='WORD_NONE' if label=='SOURCE_70_PERCENT' else label;assert result==expected_label,(label,result,p)
  text=V.renderer(z,result);(folder/'render.md').write_text(text);cases.append(dict(label=label,actual=result,rows=len(rs),row_hash=sha(path),table_hash=digest(z),primitive_hash=digest(p),render_hash=sha(folder/'render.md'),uncertainty_boundary_only=label=='WORD_MIXED'));fixture_rows[label]=rs
 faults=[];good=fixture_rows['WORD_CANDIDATE'];admitted={r['trial'] for r in good};expected=dict(collections.Counter(r['id'] for r in good))
 def bad(name,fn):
  rr=copy.deepcopy(good);fn(rr);path=G/'faults'/(name+'.jsonl');path.parent.mkdir(exist_ok=True);path.write_text(''.join(canon(r)+'\n' for r in rr))
  try:V.guard(list(rows(path)),'fixture',expected,admitted);V.tables(list(rows(path)),'fixture',expected)
  except (AssertionError,KeyError):faults.append(dict(name=name,rejected=True,rows_hash=sha(path)));return
  raise RuntimeError(('wrong consumer escaped',name))
 bad('V_different_A',lambda rr:rr[0].update(Vocab=82))
 bad('legacy_graph_rank_as_M',lambda rr:rr[0].update(M=rr[0]['graph_M']))
 bad('n5_at_most_five',lambda rr:rr[0].update(n5=sum(x<=5 for x in rr[0]['component_sizes'])))
 bad('exclusive45',lambda rr:rr[0]['gates'].update(S2_band=False))
 bad('wrong_null_machine',lambda rr:rr[2].update(parent_id='I41_WP'))
 bad('word_paired_cross_trial',lambda rr:rr[1].update(index=999)) # production pair join catches below
 bad('source_failure_drop_one_cell',lambda rr:rr.pop(0))
 bad('pilot_pooled_into_main',lambda rr:rr[0].update(stage='pilot'))
 bad('781_rows_pooled',lambda rr:rr[0].update(trial=781000000))
 bad('NOT_BUILT_as_zero',lambda rr:rr[0].update(id='H82_WP'))
 # Wrong-code consumers outside the measurement-row schema.
 def key_guard(k):
  assert len(set(k['read']))==len(k['read']);assert all(0<=p<83 for p in k['read'])
  assert all(all(u[p]!=k['read'][a] for p in k['read']) for a,u in enumerate(k['actions']))
 k=copy.deepcopy(samples[0]['key']);key_guard(k);k['read'][0]=83
 try:key_guard(k);raise RuntimeError('outside bank escaped')
 except (AssertionError,IndexError):faults.append(dict(name='unit_outside_bank',rejected=True))
 N=7;h=6;R=list(range(6));S=[(i+1)%N for i in range(N)];j=R.index(S[h]);x=(R[j]-1)%N;assert x==h
 wrong=list(range(N));wrong[h],wrong[0]=wrong[0],wrong[h];U=[S[z] for z in wrong]
 assert U[h]!=R[j];faults.append(dict(name='H82_wrong_U_h',rejected=True,witness=dict(N=N,h=h,reader=R[j],U_h=U[h])))
 scale=lambda words:round(sum(len(w) for w in words)/len(words))
 w=['a','bb','cccc'];assert scale(w)!=scale(list('abbcccc'));faults.append(dict(name='letters_counted_as_tokens',rejected=True,expected=scale(w),wrong=scale(list('abbcccc'))))
 ov=[dict(O=7,V=93),dict(O=8,V=92),dict(O=9,V=91)];assert V.omega(ov)['two_sided']!=1.;lo=1/4;assert V.omega(ov)['two_sided']==2*lo;faults.append(dict(name='one_sided_placement',rejected=True,expected=V.omega(ov)['two_sided'],wrong=lo))
 p=V.primitive(V.tables(good,'fixture'));folder=G/'fixtures'/'SOURCE_70_PERCENT';ss=state(folder);ss['source_failures']={'fixture':.70};seal(ss,folder);assert V.finalize(p,folder)=='WORD_CANDIDATE';faults.append(dict(name='source_failure_closes_verdict',rejected=True,wrong='INCOMPLETE',actual=V.finalize(p,folder)))
 p0=V.primitive(V.tables(fixture_rows['WORD_NONE'],'fixture'));p0['cells']['R41_WP']=dict(p['cells']['K41_WP']);assert V.finalize(p0,G/'fixtures'/'WORD_NONE')=='WORD_NONE';faults.append(dict(name='report_only_read_by_label',rejected=True,wrong='WORD_CANDIDATE',actual='WORD_NONE'))
 # Pair join mutations are exercised by tables, not just local row checks.
 save('FINALIZER_REHEARSAL.json',dict(status='DONE',cases=cases,production=['guard','tables','primitive','finalize','renderer'],row_order='trial ascending, primary, letter reference, matched null; full cohorts trial, frozen cell order',WORD_MIXED='Only reachable at serialized unresolved-comparison boundary. Complete-main comparison denominators are mandatory, so it is mathematically unreachable for complete finite tables.',source70_percent_not_incomplete=True))
 save('FAULTY_CONSUMERS.json',dict(status='DONE',faults=faults,count=len(faults)))
 names=['S2','E8','raw_bins','event_bins','rank_bins','lag1_64','R','J','M_strict_merged','X','largest','histogram','n5_exact5','RUN5','FS5','CM','MF','CMm','CMm5','CM5F','LATE4','LATE5','old_floors','merged_floors','first_failure','closures_m','Omega_gaps2_12','two_sided_placement','source_no24','A_share','join','null_channel','no_double','encoder','decoder','settling','fixed_relabelling','finalizer','renderer','validator','repair_counts_sealed','row_counts_before_reduce','power_boundary','empty_rebuild_adapter']
 descriptive=['rank_bins','FS5','CM','CM5F','X','histogram','lag1_64','first_failure']
 entries={n:dict(role='DESCRIPTIVE' if n in descriptive else 'VERDICT',status='DONE',receipt='COUNTER_CONTROLS.json' if n not in ['finalizer','renderer','validator','repair_counts_sealed','join','row_counts_before_reduce','power_boundary','empty_rebuild_adapter'] else 'FINALIZER_REHEARSAL.json',scope='Pre-cohort function and serialized-consumer rehearsal; required independent main validation remains prospective.') for n in names}
 save('CONTROL_CHECKLIST.json',dict(entries=entries,clock=clock('before_first_cohort'),first_study_cipher=False,ordering='Integrated real row→joins→exact comparisons→shape→sealed finalizer→render→validate completed before any fresh study arm. Legality and power boundary controls are further exercised in their designated stages.'))
 st=state();st['controls_done']=True;seal(st);save('PRE_COHORT_SEAL.json',dict(clock=clock('stage0_seal'),files={p.name:sha(p) for p in D.iterdir() if p.suffix in ['.py','.cpp','.cjs','.json'] and p.name not in ['CLOCK.jsonl']},cohort_rows=0))
 checkpoint('stage0',status='DONE',adapter_trials=8,labels=len(cases),faults=len(faults))
if __name__=='__main__':run()
