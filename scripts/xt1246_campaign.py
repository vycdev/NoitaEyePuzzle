"""Paired synthetic pilot/ladder, output sealing before evaluator reveal."""
from xt1246_engine import *
from xt1246_contrast import shuffle
def a27(z):
 # Reuse precisely the previously authenticated scalar rule as pure code.
 # No old module executes; all caches/training copies belong to this task.
 if not hasattr(a27,'fn'):
  tree=ast.parse((ROOT/'scripts/cr1242_run.py').read_text());nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=='a27'];ns=dict(_A27=None,GEN=G,ROOT=ROOT,ABC=ABC,collections=collections,math=math,hashlib=hashlib,Path=Path,read=lambda p,purpose:Path(p).read_bytes());exec(compile(ast.Module(body=nodes,type_ignores=[]),'authenticated_A27_scalar','exec'),ns);a27.fn=ns['a27']
 return a27.fn(z)
def make(label,seed,lang,law,engine,rung,cap=600,truth=None,null=False):
 if truth is None:truth=plant('U',seed,lang,book_index=0 if lang=='EN'else 1)
 # U is an explicit conditional paired source prior. D/S3 themselves are
 # kept distinct in solver inputs; every supplied equality is true in both.
 ap=G/'evaluator'/(label+'.json');ip=G/'inputs'/(label+'.txt');assert not ap.exists()and not ip.exists();ap.write_text(json.dumps(truth));export(ip,truth,law,rung,engine,cap)
 return dict(label=label,seed=seed,language=lang,law=law,engine=engine,rung=rung,cap=cap,null=null,input=str(ip.relative_to(ROOT)),answer=str(ap.relative_to(ROOT)),input_sha256=pin(ip)['sha256'],answer_sha256=pin(ap)['sha256'])
def grade(e):
 o=parse(ROOT/e['output']['path'],e['engine'],e['law']);truth=load(ROOT/e['answer']);grid,nc=schema(e['law']);g={k:e[k]for k in ('label','language','law','engine','rung','cap','null')};g.update(status=o['status'],nodes=o['nodes'],leaves=o['leaves'],seconds=o['seconds'],max_cells=o['max_cells'],owner=False,strict=False,exact=False,reencrypt=False,readable=False,correct=0)
 if 'partial_values'in o:
  zz=[[o['partial_values'][k]for k in row]for row in grid];known=[(b,t,v)for b,row in enumerate(zz)for t,v in enumerate(row)if v!=255];wrong=[(b,t)for b,t,v in known if v!=truth['plain'][b][t]];g.update(partial_positions=o['partial_positions'],partial_assigned=len(known),partial_correct=sum(v==truth['plain'][b][t]for b,t,v in known),partial_first_wrong=list(wrong[0])if wrong else None)
 if o['status']=='SAT':
  z=[[o['class_values'][k]for k in row]for row in grid];assert sorted(o['key'])==list(range(83))and legal(z,e['law']);assert encode(z,o['key'])==truth['ct']and inverse_encode(z,o['key'])==truth['ct']and decode(truth['ct'],o['key'])==z;surf=render(z);diff=[dict(body=b,cell=t,planted=x,recovered=y)for b,(p,q)in enumerate(zip(truth['surface'],surf))for t,(x,y)in enumerate(zip(p,q))if x!=y];correct=1027-len(diff)
  strict=False
  for perm in itertools.permutations((23,24,25)):
   mp=list(range(27));mp[23:26]=perm
   if all(mp[x]==y for p,q in zip(truth['plain'],z)for x,y in zip(p,q)):strict=True;break
  features=a27(surf);g.update(correct=correct,reencrypt=True,source_legal=True,key_sha256=hashlib.sha256(bytes(o['key'])).hexdigest(),A27=features,readable=features['accepted_v3'],selected_seconds=o.get('best_found_seconds',o['seconds']),full_text_path=str((G/'outputs'/(e['label']+'_full_text.json')).relative_to(ROOT)))
  (ROOT/g['full_text_path']).write_text(json.dumps(dict(key=o['key'],inner=[''.join(ABC[v]for v in row)for row in z],surface=[''.join(ABC[v]for v in row)for row in surf],differences=diff,physical_replay=True)))
  within=o.get('best_found_seconds',o['seconds'])<=e['cap'];g['selected_within_cap']=within
  if not e['null']:g.update(owner=correct>=1007 and within,strict=correct>=1007 and strict and within,exact=correct==1027 and within,differences=diff,equivalence='Both legal keys replay identical full ciphertext; recovered legal key certifies every residual alternative.')
 return g
def pilot_freeze():
 clock('stage3_pilot_freeze');dump('PILOT_FREEZE1246',dict(utc=utc(),source_law='Uintersection subset of D and S3; both arms true. This is development-only and does not assert U matches Eye. U is separately excluded on Eye by an exact involution certificate.',plant_law='D with S3copies additionally retained as conditional paired prior',seeds=[1246003000000,1246003000001],languages=['EN','FI'],rung='L20',cap=600,engine='chrono',arms=['D','S3'],pilot_rule='Continue iff either paired status differs, consistent deepest depth differs by>=1, or firstselectedleaf times differ by>=20%and>=0.1seconds. Use selected-leaf time, not total600s maximization time. Otherwise UNPOWERED_TIES.',model=pin(R/'TIELAWS1246.json'),engine_pin=pin(R/'ENGINES1246.json'),controls=pin(R/'NATIVE_CONTROLS1246.json'),code=pin(__file__)))
 checkpoint('EXTRATIES1246 stage3 freeze paired D versus S3 L20 pilot')
def pilot_run():
 clock('stage3_pilot_start');rows=[]
 for i,lang in enumerate(('EN','FI')):
  truth=plant('U',1246003000000+i,lang,book_index=i)
  entries=[make(f'pilot_{i}_{law}',1246003000000+i,lang,law,'chrono',20,truth=truth)for law in ('D','S3')];rows+=batch(entries)
 dump('PILOT_SEAL1246',dict(utc=utc(),rows=rows,all_outputs_sealed_before_answers=True));checkpoint('EXTRATIES1246 seal all paired pilot outputs before grading')
def pilot_grade():
 rows=load(R/'PILOT_SEAL1246.json')['rows'];gg=[grade(e)for e in rows];changed=[]
 for i in range(2):
  a,b=gg[2*i:2*i+2];ta=a.get('selected_seconds');tb=b.get('selected_seconds');td=ta is not None and tb is not None and abs(ta-tb)>=.1 and abs(ta-tb)>=.2*max(ta,tb);depth=sum(a.get('partial_positions',[a['max_cells']]))!=sum(b.get('partial_positions',[b['max_cells']]));changed.append(dict(case=i,status_change=a['status']!=b['status'],depth_change=depth,first_leaf_time_change=bool(td),measurable=a['status']!=b['status']or depth or bool(td)))
 verdict='POWER_MEASURABLE'if any(x['measurable']for x in changed)else'UNPOWERED_TIES';dump('PILOT1246',dict(utc=utc(),rows=gg,paired=changed,verdict=verdict));print(verdict,flush=True);checkpoint('EXTRATIES1246 grade sealed paired pilot '+verdict)
def ladder_freeze():
 clock('stage3_ladder_freeze');assert load(R/'PILOT1246.json')['verdict']=='POWER_MEASURABLE';stage3start=next(json.loads(x)['utc']for x in (R/'CLOCK1246.jsonl').read_text().splitlines()if json.loads(x)['stage']=='stage3_engine_prepare');deadline=min(datetime.datetime.fromisoformat(stage3start)+datetime.timedelta(minutes=75),START+datetime.timedelta(hours=3,minutes=20))
 dump('LADDER_FREEZE1246',dict(utc=utc(),deadline_utc=deadline.isoformat(),law='D',conditional_source_prior='Uintersection so bothDandS3armstrue. ExactUonEyeexclusion prevents interpreting this as support for all extra repeats.',rungs=['OT12','R'],engines=['amortized','chrono'],arms=['D','S3'],plants=4,nulls=2,cap_seconds=600,seeds_base=1246004000000,order='OT12thenR; amortizedthenchrono; eachengine D/S3paired;4plants ENENFIFIthen2nulls. Eachfreshpacketsharedacross4arms. No call launchedunless600s+20sfitstage. All48outputs(orunrun decisions)sealed+pushedbeforeanyladderanswerreveal.',success='>=3/4owner (>=1007/1027characters+legalkey+fullreencryptioncertifiedresidual),0readablenulls,complete4+2cohort; strictglobalXYZpermutationseparate.',actual_condition='Onlyfullypoweredrungthenfreshheldback4+2gate. No L20actual. No retroactive600screditforlongercalls.',time_feasibility='48calls*600s/2workers=14400s worstcase, exceeds75min. Explicitunrunatstageboundary; capsneverUNSAT; unrunnotfailures/exclusions.'))
 checkpoint('EXTRATIES1246 stage3 freeze paired OT12 R ladder and time boundary')
def ladder_run():
 freeze=load(R/'LADDER_FREEZE1246.json');deadline=datetime.datetime.fromisoformat(freeze['deadline_utc']);cases={};planned=[]
 for rungname,rung in [('OT12',12),('R',0)]:
  offset=0 if rung else 100000
  truths=[plant('U',1246004000000+offset+i,lang,book_index=i%2)for i,lang in enumerate(('EN','EN','FI','FI'))]
  for j,i in enumerate((0,2)):
   t=dict(truths[i]);t['ct'],cert=shuffle(t['ct'],1246004900000+offset+j,'shuffle');t['null_certificate']=cert;truths.append(t)
  # Complete a potentially powered law arm before comparative baselines:
  # each wave remains paired D/S3 and carries identical source/key/null.
  for engine in ('amortized','chrono'):
   for i in (0,1,2,3,4,5):
    for law in ('D','S3'):
     label=f'ladder_{rungname}_{engine}_{i}_{law}';planned.append(make(label,truths[i]['seed'],truths[i]['language'],law,engine,rung,truth=truths[i],null=i>=4))
 rows=[];unrun=[]
 for start in range(0,len(planned),2):
  if(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(seconds=620))>deadline:
   unrun=[dict(label=e['label'],engine=e['engine'],law=e['law'],rung=e['rung'],null=e['null'],status='UNRUN_STAGE_TIME_LIMIT')for e in planned[start:]];break
  rows+=batch(planned[start:start+2]);dump('LADDER_PROGRESS1246',dict(utc=utc(),rows=rows,answers_unopened=True))
 dump('LADDER_SEAL1246',dict(utc=utc(),rows=rows,unrun=unrun,planned=48,answers_unopened=True));clock('stage3_ladder_sealed');checkpoint('EXTRATIES1246 seal all completed ladder outputs and unrun decisions before grade')
def ladder_grade():
 seal=load(R/'LADDER_SEAL1246.json');gg=[grade(e)for e in seal['rows']];arms=[]
 for rung in (12,0):
  for engine in ('chrono','amortized'):
   for law in ('D','S3'):
    rows=[g for g in gg if(g['rung'],g['engine'],g['law'])==(rung,engine,law)];pp=[r for r in rows if not r['null']];nn=[r for r in rows if r['null']];owner=sum(r['owner']for r in pp);arms.append(dict(rung=rung,engine=engine,law=law,plants=len(pp),nulls=len(nn),owner=owner,strict=sum(r['strict']for r in pp),exact=sum(r['exact']for r in pp),readable_nulls=sum(r['readable']for r in nn),complete=len(pp)==4 and len(nn)==2,powered=owner>=3 and len(nn)==2 and not any(r['readable']for r in nn)and len(pp)==4))
 dump('LADDER_GRADES1246',dict(utc=utc(),rows=gg,arms=arms,unrun=seal['unrun'],gate_required=any(a['powered']and a['law']=='D'for a in arms)));checkpoint('EXTRATIES1246 grade sealed ladder and record powered-rung eligibility')
if __name__=='__main__':globals()[__import__('sys').argv[1]]()
