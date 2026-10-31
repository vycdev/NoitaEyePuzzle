print('771_REBUILD_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from campaign771 import *
def run():
 empty=G/'empty_rebuild/controls';empty.mkdir(parents=True,exist_ok=True);receipts=[];source=load(P/'SOURCE_AUDIT.json');settings=load(P/'SETTINGS.json')['settings'];ss=list(stream(G/'source_audit/sources.jsonl'));rates={m:load(P/'KERNEL_TABLES.json')['groups']['763/'+m+'/ALL']['pooled']for m in ['K0','R_6_3']};out={};surviving=[]
 with Node()as node:
  for dial in [d for d in settings if d.get('tile')]:
   vv=[s for s in ss if s['law']==dial['id']]
   if not vv:
    assert source['settings'][dial['id']]['status']=='CAPACITY_INFEASIBLE';fail=guarded_source(node,dial['id'],trial(771510000,0),0);out[dial['id']]=dict(status='CAPACITY_INFEASIBLE',n=0,scope=fail['scope'],receipt=fail);continue
   assert len(vv)==64,'source input row count before reduce';ps=[]
   for s in vv:audit_final(s);ps.append(source_predictions(s,rates))
   mr=statistics.median(v['R']for v in ps);mj=statistics.median(v['J']for v in ps);legal=.85*363<=mr<=1.15*363 and .85*111<=mj<=1.15*111
   out[dial['id']]=dict(status='LEGAL'if legal else'OUT_OF_SOURCE_BAND',n=64,R=D.describe([v['R']for v in ps]),J=D.describe([v['J']for v in ps]),M=D.describe([v['M']for v in ps]),largest=D.describe([v['largest']for v in ps]),five_tie_bins=[D.describe([v['machines']['K0']['ties'][b]for v in ps])for b in range(5)],predicted_S2={m:D.describe([v['machines'][m]['S2']for v in ps])for m in rates},planned_passages=D.describe([v['passages']for v in ps]),planned_closures=D.describe([v['closures']['total']for v in ps]),new_passages_by_tile_alone=False)
   if legal:surviving.append(dial['id'])
 rebuilt=dict(status='DONE',settings=out,surviving=surviving,separate_checks='767 donor replay; independent24-slice graph; explicit no-same-clock24; public book hashes and whole windows',all_final_sources_checked=True);assert canon(rebuilt)==canon(source);save('SOURCE_AUDIT.json',rebuilt,empty);receipts.append(dict(table='SOURCE_AUDIT.json',canonical_hash=digest(rebuilt)))
 rr=list(stream(G/'frontier/rows.jsonl'));assert len(rr)==64*2*len(surviving);options=[]
 for j,law in enumerate(surviving):
  vv={m:[r for r in rr if r['id']==law+'__'+m]for m in ['K0','R_6_3']};ee={m:eligible(v)for m,v in vv.items()};options.append(dict(law=law,eligible=any(ee.values()),machines=ee,score=min(rank(v,j)for v in vv.values())))
 ranked=sorted(options,key=lambda x:x['score']);tile=next((x['law']for x in ranked if x['eligible']),None)
 for name,z in [('FRONTIER_RANK.json',dict(options=ranked)),('CHOSEN.json',dict(tile=tile,status='ELIGIBLE'if tile else'NO_ELIGIBLE_ARM'))]:assert canon(z)==canon(load(P/name));save(name,z,empty);receipts.append(dict(table=name,canonical_hash=digest(z)))
 import power771 as power
 oldsave,oldstate,oldseal,oldfinal=power.save,power.state,power.seal,power.finalizer;controlhash=sha(P/'CONTROL_LEDGER.json');planning=empty/'planning';planning.mkdir(exist_ok=True);planned=copy.deepcopy(state());planned['complete']=True;planned['repairs']['post_no_value']=[];save('REPAIRS.json',planned['repairs'],planning);seal(planned,planning);assert sha(planning/'CONTROL_LEDGER.json')==load(P/'MAIN_FREEZE.json')['controls'],'exact historical planning state, before channel failure'
 power.save=lambda n,x,base=empty:save(n,x,base);power.state=lambda:state(planning);power.seal=lambda s:seal(s,planning);power.finalizer=lambda z,cells:finalizer(z,cells,planning)
 try:power.run()
 finally:power.save,power.state,power.seal,power.finalizer=oldsave,oldstate,oldseal,oldfinal
 assert sha(P/'CONTROL_LEDGER.json')==controlhash,'power rebuild restores sealed state'
 for name in ['POWER.json','POWER_BOUNDARIES.json','NECESSARY_POWER_CAP.json']:assert canon(load(empty/name))==canon(load(P/name));receipts.append(dict(table=name,canonical_hash=digest(load(empty/name))))
 # Actual finalizer/renderer/validator on each stored serialized fixture in an
 # isolated sealed ledger, with no reliance on a fixture default in production.
 from control771 import initial
 from decision771 import validate
 rehearsed=[]
 changes={'FAILED_CONTROL':dict(controls_done=False),'INCOMPLETE':dict(complete=False),'UNPOWERED':dict(powered=False),'NO_ELIGIBLE_ARM':dict(tile_eligible=False)}
 for expected in ['FAILED_CONTROL','INCOMPLETE','UNPOWERED','NO_ELIGIBLE_ARM','NULL_REACHES','FULL','CLEAN_CM5','CLEAN_NONE']:
  rr=load(G/'fixtures'/(expected+'.json'));assert len(rr)==384;validate(rr,'fixture');z=tables(rr,['TILE_FIX__K0'],'fixture');base=empty/expected;base.mkdir(exist_ok=True);rep=load(P/'REPAIRS.json');save('REPAIRS.json',rep,base);s=initial();s['repairs']=rep;s.update(changes.get(expected,{}));seal(s,base);v=finalizer(z,['TILE_FIX__K0'],base);assert v['cells']['TILE_FIX__K0']==expected;save('TABLE.json',z,base);save('LABEL.json',v,base);(base/'LABEL.txt').write_text(renderer(v));prior=next(x for x in load(P/'FINALIZER_REHEARSAL.json')['fixtures']if x['label']==expected);assert prior['table_hash']==digest(z)and prior['render_hash']==hashlib.sha256(renderer(v).encode()).hexdigest();rehearsed.append(expected)
 save('CONTROL_TABLES_REBUILD.json',dict(status='PASS',tables=receipts,finalizer_all_labels=rehearsed,empty_directory=str(empty.relative_to(ROOT)),input_counts_asserted_first=True));return receipts
