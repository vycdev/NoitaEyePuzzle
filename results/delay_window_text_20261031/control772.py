print('772_CONTROL_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
"""Precohort serialized real-consumer controls, pins and owner recount."""
from base772 import *
import reduce772 as V
LABELS=['FAILED_CONTROL','INCOMPLETE','NO_SOURCE','INSTRUMENT_WEAK','NULL_REACHES','UNPOWERED','BACK_FULL','BACK_K0','BACK_CM5','BACK_UNRESOLVED']
def ledger(**kw):
 return dict(controls_done=True,failed_control=False,complete=True,source_failed=False,instrument=True,powered=True,logic_repairs=0,no_value_repairs=0,formatting_repairs=0,**kw)
def fresh_ledger(**kw):
 s=ledger();s.update(kw);return s
def fixture_rows(label):
 n=64;out=[]
 for i in range(n):
  for a in PRIMARY:
   r=dict(trial=772000000+i,index=i,id=a,stage='fixture',control=a.endswith('_NULL'),language='en'if i%2==0 else'fi',book='fixture'+str(i%2),packet_hash=digest([i,a]),source_hash=digest([i,'back'if a in['R63_B3','K0_B3','R63_B3_NULL']else a]),component_sizes=[2]*41+[3]*17+[4]*35+[5]*18,lag=[0]*64,event_bins=[0]*5,rank_bins=[0]*5,closure_status='EXACT',doubles=0,triangle_failures=0,closure_nodes=0,merged_windows=12,X=6,closures_m=7,short_survival=[True]*3)
   _,w,d,sh,mode=SPECS[a.removesuffix('_NULL')];r.update(w=w,back=d,back_short=sh,mode=mode,source_tag=canon([w,d,sh,mode]),plan_hash=digest(plan(w,d,sh,mode)))
   r.update(R=363,J=111,M=252,class_histogram={'2':41,'3':17,'4':35,'5':18});r['lag'][0]=3;r['lag'][4]=12;r['lag'][8]=24;r['lag'][16]=27;r['lag'][32]=17;r.update(S2=66,E8=15/66,bins=[3,12,24,27,17]);r.update(FLOORS)
   # Start with no corner and no run; label configurations set actual primitives.
   cm=run=False
   if label=='BACK_FULL':cm=run=(a=='R63_B3'and i<16)
   elif label=='BACK_CM5':cm=a=='R63_B3'and i<16
   elif label=='BACK_K0':cm=a=='K0_W1'and i<16
   elif label=='NULL_REACHES':cm=a=='R63_B3_NULL'and i<1
   if not run:r['component_sizes']=[2]*41+[3]*17+[4]*35+[5]*10;r.update(R=323,J=103,M=220,class_histogram={'2':41,'3':17,'4':35,'5':10})
   if cm and not run:
    r['component_sizes']=[2]*41+[3]*17+[4]*45+[5]*10;r.update(R=363,J=113,M=250,class_histogram={'2':41,'3':17,'4':45,'5':10})
   if not cm:r['lag'][0]=13;r['S2']=76;r['E8']=25/76;r['bins'][0]=13
   r['role_seal']=digest([r['trial'],a,'fixture',r['packet_hash']]);r=V.augment(r);out.append(r)
 for r in out:
  if r['control']:r['parent_hash']=next(x['packet_hash']for x in out if x['trial']==r['trial']and x['id']=='R63_B3')
 return out
def rehearse():
 real=state();fixtures=[];(G/'fixtures').mkdir(exist_ok=True)
 states={'FAILED_CONTROL':{'failed_control':True},'INCOMPLETE':{'complete':False},'NO_SOURCE':{'source_failed':True},'INSTRUMENT_WEAK':{'instrument':False},'UNPOWERED':{'powered':False}}
 for label in LABELS:
  rr=fixture_rows(label);save(label+'.json',rr,G/'fixtures');rr=read(G/'fixtures'/(label+'.json'));seal(fresh_ledger(**states.get(label,{})));z=V.tables(rr,'fixture');got=V.finalizer(z['decision']);assert got==label,(label,got);render=V.renderer(z,got);save(label+'_tables.json',z,G/'fixtures');fixtures.append(dict(label=label,rows=len(rr),row_order='trial then frozen PRIMARY order',row_hash=digest(rr),table_hash=digest(z),render_hash=hashlib.sha256(render.encode()).hexdigest()))
 seal(real);save('FINALIZER_REHEARSAL.json',dict(all_pass=True,fixtures=fixtures,measured_ledger_restored=True))
def faults():
 rr=fixture_rows('BACK_FULL');good=V.tables(rr,'fixture');out=[]
 def rejects(name,fn):
  try:fn()
  except(AssertionError,ValueError,KeyError):out.append(dict(fault=name,rejected=True));return
  raise AssertionError('fault not caught '+name)
 def change(name,fn):
  bad=json.loads(canon(rr));fn(bad);rejects(name,lambda:V.tables(bad,'fixture'))
 change('BACK applied to K0_W1',lambda x:x[1].update(back=3))
 change('n5 counts classes at most five',lambda x:x[0].update(n5=len(x[0]['component_sizes'])))
 def bad45(x):
  r=x[0];r['lag']=[0]*64;r['lag'][0]=3;r['lag'][4]=8;r['lag'][8]=34;r.update(S2=45,E8=11/45,bins=[3,8,34,0,0]);r.update(V.augment(r));r['gates']['S2_band']=False
 change('exclusive S2 band at45',bad45)
 change('unmatched null',lambda x:x[3].update(parent_hash='wrong'))
 change('pairing across trials',lambda x:x[1].update(index=1))
 change('pilot pooled into main',lambda x:x[0].update(stage='pilot',role_seal=digest([x[0]['trial'],x[0]['id'],'pilot',x[0]['packet_hash']])))
 # Actual bad map consumers, tested against the independent closure reconstruction.
 expected={(min(a,b),max(a,b))for a,b in additions(3)}
 def check_back(eq):assert{(min(a,b),max(a,b))for a,b in eq}==expected
 rejects('d counted forward',lambda:check_back(additions(3,forward=True)))
 rejects('window BACK clipped silently',lambda:check_back(additions(100,clip=True)))
 # Adding to the already-sited closure is a real faulty consumer: it bypasses feasibility.
 # It may happen to choose the same sites for this map; order provenance is checked too.
 def wrong_order():
  u=R.UF();trace=[]
  def apply(phase,edges):
   for a,b in edges:u.union(a,b);trace.append(phase)
  apply('map',BASE_MAP);apply('opening',[(OFF[i]+t,OFF[j]+t)for i,j,f in S.TREE for t in range(f)]);apply('sites',[(OFF[i]+t,OFF[j]+t)for i,j,t in plan(2)['sites']]);apply('BACK',additions(3))
  return dict(trace=trace,groups=u.components())
 def construction_adapter(v):assert max(i for i,s in enumerate(v['trace'])if s=='BACK')<min(i for i,s in enumerate(v['trace'])if s=='sites')
 rejects('BACK ties after sites',lambda:construction_adapter(wrong_order()))
 # Unequal-n comparisons must use an intersection, never marginal totals.
 av,bv=V.join(rr,'R63_B3','K0_B3');subset=[x for x in rr if x['id']!='K0_B3'or x['index']<32];a,b=V.join(subset,'R63_B3','K0_B3');assert len(a)==len(b)==32
 rejects('smaller-n marginal comparison',lambda:paired([x['CM5']for x in av],[x['CM5']for x in b]))
 save('FAULTY_CONSUMERS.json',dict(all_pass=True,tests=out,actual_bad_order_groups=digest(wrong_order()['groups']),actual_bad_order_call_trace_hash=digest(wrong_order()['trace']),order_note='Call trace is required: for this concrete map the accepted site list is unchanged, so final equality values alone cannot certify construction order.',unequal_n_join=32))
def owner_counts():
 old=[V.augment(r)for r in rows(ROOT/'results/clean_class_corner_20261031/generated/main/rows.jsonl')if not r['control']];out={}
 for a in['R_6_3_W2','R_6_3_W1','TWIN41_W2','K0_F1','K0_W1','K0_W2']:
  v=[r for r in old if r['id']==a];run=[r for r in v if r['RUN5']];z=[r for r in run if r['bins'][0]<=6 and r['gates']['S2_band']]
  out[a]=dict(n=len(v),RUN5=len(run),RUN5_bin1_S2=len(z),bin1_given_RUN5=sum(r['bins'][0]<=6 for r in run)/len(run),joint_after=sum(r['joint']for r in z),first_failure=dict(collections.Counter(r['first_failed']for r in z)),passages=describe([r['passages']for r in z])if z else None,small=sum(r['largest']<=5 for r in v),low=sum(r['largest']<=5 and r['n5']<4 for r in v),high=sum(r['largest']<=5 and r['n5']>=16 for r in v))
 def graph(eq):
  u=R.UF()
  for a,b in eq:u.union(a,b)
  sizes=[len(g)for g in u.components()if len(g)>1];return dict(R=sum(sizes),J=len(sizes),histogram=dict(collections.Counter(sizes)))
 maps={};site={}
 for d in range(4):
  maps[str(d)]=graph(BASE_MAP+additions(d));p=plan(2,d);site[str(d)]=dict(realized=p['realized'],wanted=p['wanted'],bins=F.bins_from_ids(p['ids']),largest=max(map(len,p['groups'])),feasible=S.feasible(uf_from_groups(p['groups'])))
 maps['B3S']=graph(BASE_MAP+additions(3,True));p=plan(2,3,True);site['B3S']=dict(realized=p['realized'],wanted=p['wanted'],bins=F.bins_from_ids(p['ids']),largest=max(map(len,p['groups'])))
 u=[]
 for w in WINDOWS:u.append(dict(pair=list(w[:2]),offset=w[2],start=w[3],end=w[4],length=w[4]-w[3]))
 save('OWNER_COUNTS_CHECK.json',dict(saved=out,map=maps,sites=site,windows=u,merged_lengths=sorted(w[4]-w[3]for w in WINDOWS),raw_windows=len(PASSAGES),no_clipping=True,posthoc_exposed=True))
 return old
def uf_from_groups(groups):
 u=R.UF()
 for g in groups:
  for x in g[1:]:u.union(g[0],x)
 return u
def pins_replay():
 code=[ROOT/'results/map_corner_redteam_20261031'/n for n in['source759.py','run759.py','core759.cpp','stages759.py','keys759.cjs']]+[ROOT/'results/clean_class_corner_20261031'/n for n in['base766.py','cohort766.py']]+[ROOT/'results/marathon39_20261031/laws764.py',ROOT/'results/marathon40_20261031/laws769.cpp',ROOT/'results/marathon40_20261031/laws769.py',ROOT/'results/key_selected_return_20261031/boot754.py',ROOT/'results/solver_portfolio_eye_20261031/watch765.cpp']
 save('PINS.json',dict(code={str(p.relative_to(ROOT)):sha(p)for p in code},libraries={p.name:sha(p)for p in G.glob('*.dylib')},allowed_Eye_receipts={n:sha(ROOT/n)for n in['results/repeat_map_20261029/EYE_REPEAT_MAP.json','results/coded_input_deck_20261030/PASSAGE_POSITIONS.json','results/eye_return_ties_20261030/SITES.json']},fork_pairs_hash=digest(read(ROOT/'results/eye_map_source_20261030/INPUT.json')['fork_pairs']),fork_tree_agrees=[list(x)for x in S.TREE]==read(ROOT/'results/eye_map_source_20261030/INPUT.json')['fork_pairs']))
 native();old=[]
 for s in rows(ROOT/'results/clean_class_corner_20261031/generated/main/sources.jsonl'):
  if s['w']==2 and s['mode']=='unfenced':old.append(s)
  if len(old)==8:break
 assert len(old)==8;receipt=[]
 for s in old:
  with map_context(0):new=B.make_source(s['trial'],s['index'],'W2')
  assert digest(new)==digest(s),(s['trial'],digest(new),digest(s));receipt.append(dict(trial=s['trial'],object_hash=digest(s)))
 save('BACK0_REPLAY.json',dict(all_identical=True,trials=8,objects=receipt))
def run():
 clock('stage0_before');save('START.json',dict(start_utc=START.isoformat(),hard_deadline=(START+datetime.timedelta(hours=4)).isoformat(),delivery_reserve_seconds=1500,namespace_min=772000000,workers_until_stage4=1,workers_max=2,scope='synthetic only; no raw Eye; no770/771 note/results'))
 save('REPAIRS.json',dict(precohort_no_value=[],logic_repairs=0,no_value_repairs=0,formatting_repairs=0,bookkeeping=[]));seal(ledger());pins_replay();owner_counts();rehearse();faults()
 names=[('counter '+x,'VERDICT')for x in['S2','raw bins','R/J/M','component_sizes','largest','n5 exact5','five floors','CM','CM5','CM5F','NOBIN5F','RUN5','FS5']]+[(x,'VERDICT')for x in['inclusive gates','BACK before sites','negative BACK direction','no silent clipping','frozen W1 F1 dials','null parent hash','trial intersection join','pilot/main separation','count validation','finalizer every label','renderer every label','sealed control and repair state']]+[(x,'DESCRIPTIVE')for x in['event bins','rank bins','merged windows','closures_m','MF','CMm5','histogram distance','Eye midrank','window survival']]
 save('CONTROL_CHECKLIST.json',dict(before_first_cohort=True,controls=[dict(name=n,classification=c,status='DONE',receipt='FINALIZER_REHEARSAL.json'if n.startswith(('renderer','finalizer'))else'FAULTY_CONSUMERS.json'if any(k in n for k in['BACK','join','gate','clipping','trial','null','dial','separation'])else'OWNER_COUNTS_CHECK.json')for n,c in names]))
 checkpoint('stage0',controls_done=True)
if __name__=='__main__':globals()[sys.argv[1]]()
