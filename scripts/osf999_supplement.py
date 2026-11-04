"""Complete the ORIGINAL capacity-surviving fallback menu, without retries."""
from osf999_common import *
from osf999_laws import menu,state
from osf999_power import source,plant
from osf999_pilot import null_plain
from osf999_solver import run,score
def freeze():
 old=read(R/'PILOT_FREEZE999.json');done={(m['A'],m['map']['id'])for m in old['fallback']};maps={m['id']:m for m in menu()};members=[]
 for z in read(R/'EYE_LAWS999.json')['rows']:
  if z['fallback_capacity']['label']=='CAPACITY_HOLDS'and(z['A'],z['map'])not in done:
   m=dict(maps[z['map']]);active=len({state(m,[x])for x in range(83)});m['nominal_states']=m['r'];m['r']=active;members.append(dict(id=f'H2_A{z["A"]}_'+m['id'],map=m,A=z['A'],h=2,route='menu',active_states=active))
 assert len(members)==10
 write(R/'PILOT_SUPP_FREEZE999.json',dict(members=members,restarts=old['restarts'],steps=old['steps'],cap_seconds=old['cap_seconds'],thresholds=read(R/'PILOT999.json')['thresholds'],plants=2,nulls=2,seed_namespace='999250000+1000*j+10*i; key+1, null+2, search999350000+100*j+i',model_prior='Exactly the original uniform disjoint2-homophone row prior; original997 source conditioning and original977 models unchanged.',reason='Coverage completion of ten previously untested maps from the ORIGINAL58-map/18-survivor fallback menu. No failed map is retried; no hyperparameter/score/acceptance threshold is loosened.',original_pilot_sha256=sha(R/'PILOT999.json'),source_sha256=sha(Path(__file__)),solver_sha256=sha(ROOT/'scripts/osf999_solver.cpp'),wrapper_sha256=sha(ROOT/'scripts/osf999_solver.py'),before_generation=True))
def make():
 assert(R/'PUSHED_SUPP999.json').exists();f=read(R/'PILOT_SUPP_FREEZE999.json');jobs=[]
 for j,memb in enumerate(f['members']):
  for i in range(4):
   seed=999250000+1000*j+10*i;A=memb['A'];src=source(A,seed);pt=src['plaintext'];nullinfo=None
   if i>=2:pt,nullinfo=null_plain(src,A,seed+2)
   ct,E=plant(pt,memb['map'],A,seed+1,2);name='SUPP_'+memb['id']+'_'+str(i);inp=dict(name=name,member=memb['id'],route='menu',ciphertext=ct,map=memb['map'],A=A,h=2,seed=999350000+100*j+i)
   write(G/'inputs'/(name+'.json'),inp);write(G/'answers'/(name+'.json'),dict(kind='plant'if i<2 else'null',plaintext=pt,source=src,encoding=E,true_map=memb['map'],null_certificate=nullinfo,true_score=score(pt,A)));jobs.append(name)
 write(R/'PILOT_SUPP_INPUTS999.json',dict(jobs=jobs,inputs={n:sha(G/'inputs'/(n+'.json'))for n in jobs},answer_commitments={n:sha(G/'answers'/(n+'.json'))for n in jobs}))
def execute():
 from concurrent.futures import ThreadPoolExecutor,as_completed
 f=read(R/'PILOT_SUPP_FREEZE999.json');jobs=read(R/'PILOT_SUPP_INPUTS999.json')['jobs'];calls=[]
 def one(n):
  inp=read(G/'inputs'/(n+'.json'));z=run(inp['ciphertext'],inp['map'],inp['A'],inp['seed'],h=2,restarts=f['restarts'],steps=f['steps'],cap=f['cap_seconds']);out=dict(name=n,selected=z,runs=[z],partition_attempts=[]);write(G/'outputs'/(n+'.json'),out);return dict(name=n,status=z['status'],score=z['score'],seconds=z['seconds'],calls=1,proposals=z['proposals'],output_sha256=sha(G/'outputs'/(n+'.json')))
 with ThreadPoolExecutor(max_workers=2)as pool:
  for future in as_completed([pool.submit(one,n)for n in jobs]):calls.append(future.result());clock('supplement_pilot_call',name=calls[-1]['name'])
 write(R/'PILOT_SUPP_SEAL999.json',dict(calls=calls,outputs={n:sha(G/'outputs'/(n+'.json'))for n in jobs},sealed_before_grading=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
def grade():
 f=read(R/'PILOT_SUPP_FREEZE999.json');seal=read(R/'PILOT_SUPP_SEAL999.json');rows=[]
 for n in read(R/'PILOT_SUPP_INPUTS999.json')['jobs']:
  assert sha(G/'outputs'/(n+'.json'))==seal['outputs'][n];inp=read(G/'inputs'/(n+'.json'));ans=read(G/'answers'/(n+'.json'));out=read(G/'outputs'/(n+'.json'))['selected'];correct=sum(a==b for a,b in zip(flatten(ans['plaintext']),flatten(out['plaintext'])));rows.append(dict(name=n,member=inp['member'],A=inp['A'],h=2,r=inp['map']['r'],route='menu',kind=ans['kind'],correct=correct,total=1027,accuracy=correct/1027,score=out['score'],valid=out['checks']['valid'],equivalent_residuals=out['checks']['valid']))
 summaries=[];eligible=[]
 for m in f['members']:
  rr=[z for z in rows if z['member']==m['id']];pp=[z for z in rr if z['kind']=='plant'];nn=[z for z in rr if z['kind']=='null'];threshold=f['thresholds'][f'{m["A"]}_2'];recover=sum(z['accuracy']>=.98 and z['valid']and z['score']>=threshold for z in pp);ok=recover==2 and all(z['score']<threshold for z in nn);summaries.append(dict(member=m['id'],A=m['A'],h=2,r=m['map']['r'],active_states=m['active_states'],route='menu',plant_correct=[z['correct']for z in pp],plant_scores=[z['score']for z in pp],null_scores=[z['score']for z in nn],threshold=threshold,recovered=recover,label='PILOT_RECOVERS'if ok else'PILOT_WEAK'))
  if ok:eligible.append(m)
 write(R/'PILOT_SUPP999.json',dict(rows=rows,summaries=summaries,eligible=eligible,thresholds=f['thresholds'],sealed_before_grading=True,no_failed_map_retry=True));print(canon(dict(eligible=eligible,summaries=summaries)))
if __name__=='__main__':stage('stage2_coverage_'+sys.argv[1],dict(freeze=freeze,make=make,run=execute,grade=grade)[sys.argv[1]])
