"""Prospective source-corrected cohort; original bytes remain immutable."""
from xt1246_campaign import *
import xt1246_laws as core,xt1246_engine as engine,textwrap
def clone(name,module,redirect):
 tree=ast.parse(Path(module.__file__).read_text());node=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name==name);ns=dict(vars(module));old=ns['load'];ns['load']=lambda p:old(redirect.get(str(Path(p)),p));exec(compile(ast.Module(body=[node],type_ignores=[]),'fresh_source_adapter_'+name,'exec'),ns);return ns[name]
freshplant=clone('plant',core,{str(R/'SOURCES1246.json'):R/'SOURCES_REPLACEMENT1246.json'})
freshexport=clone('export',engine,{str(G/'chrono_lm.json'):G/'fresh_chrono_lm.json'})
def prepare():
 clock('fresh_objective_prepare');src=Path(engine.__file__).read_text();body=src[src.index(' import numpy as np\n'):src.index(" dump('ENGINES1246'")];body=textwrap.dedent(body).replace("R/'SOURCES1246.json'","R/'SOURCES_REPLACEMENT1246.json'").replace('chrono_','fresh_chrono_').replace('amortized_lm.bin','fresh_amortized_lm.bin');exec(compile(body,'fresh_development_objective','exec'),globals())
 rows=[]
 for i in range(4):
  a=freshplant('D',1246008000000+i,'EN'if i<2 else'FI',book_index=i%2);label=f'fresh_control_{i}';ip=G/'inputs'/(label+'.txt');freshexport(ip,a,'D',0,'chrono',20,key=a['key'],firstsat=True);e=dict(label=label,engine='chrono',law='D',input=str(ip.relative_to(ROOT)),cap=20);r=batch([e])[0];o=parse(ROOT/r['output']['path'],'chrono','D');grid,nc=schema('D');assert o['status']=='SAT'and[[o['class_values'][k]for k in row]for row in grid]==a['plain'];rows.append(dict(case=i,exact=True,output=r['output']))
 dump('FRESH_OBJECTIVES1246',dict(utc=utc(),training=pin(R/'SOURCES_REPLACEMENT1246.json'),tables=[pin(G/'fresh_chrono_lm.json'),pin(G/'fresh_amortized_lm.bin')],algorithm='Unchangedfixed0.5EN/FIconditionalobjectives; changeprospectivelytoreplacementdevelopmentbooks only. Original tables/binaries unchanged. Fullknownkey4controls pass,0gatecredit.',controls=rows,code=pin(__file__)))
def makefresh(label,seed,lang,law,rung,truth=None,arm='baseline',null=False):
 if truth is None:truth=freshplant('U',seed,lang,book_index=0 if lang=='EN'else 1)
 ap=G/'evaluator'/(label+'.json');ip=G/'inputs'/(label+'.txt');assert not ap.exists()and not ip.exists();ap.write_text(json.dumps(truth));freshexport(ip,truth,law,rung,'chrono',600);return dict(label=label,seed=seed,language=lang,law=law,engine='chrono',binary='lookahead'if arm=='lookahead'else'chrono',arm=arm,rung=rung,cap=600,null=null,input=str(ip.relative_to(ROOT)),answer=str(ap.relative_to(ROOT)),input_sha256=pin(ip)['sha256'],answer_sha256=pin(ap)['sha256'])
def withdraw():
 clock('withdraw_colliding_source_tail');progress=load(R/'TAIL_PROGRESS1246.json');rows=progress['rows'];dump('TAIL_SOURCE_WITHDRAWAL_SEAL1246',dict(utc=utc(),rows=rows,interrupted=['tail_OT12_1_baseline','tail_OT12_1_lookahead'],unrun='AllremainingOT12andRcalls not credited or graded; sourcecollisionstop. Originalplan/generatedanswersarepreserved.',reason='OriginalFIprovideraliasesreserved. UnifiedownedexecsessionCtrlCstoppedcontroller/activeownedchildren. PythonThreadPoolshutdownandrunonefinallywait/reap ownedchildren. Exactowncommandpgrepattempt failedsysmondunavailable; noPIDsorotherprocessmetadatareturned, noPIDsignalingused.',all_answers_unopened=True));checkpoint('EXTRATIES1246 seal interrupted source-colliding tail without gate credit')
 gg=[grade(e)for e in rows];dump('TAIL_SOURCE_WITHDRAWAL_GRADES1246',dict(utc=utc(),rows=gg,fresh_book_credit=False,gate_credit=0));checkpoint('EXTRATIES1246 preserve source-colliding tail diagnostics and withdrawal')
def freeze():
 clock('fresh_freeze');dump('FRESH_FREEZE1246',dict(utc=utc(),source=pin(R/'RESERVATIONS_REPLACEMENT1246.json'),objectives=pin(R/'FRESH_OBJECTIVES1246.json'),code=pin(__file__),models=pin(R/'TIELAWS1246.json'),binaries=[pin(G/'chrono'),pin(G/'lookahead')],law='DversusS3pairedpilot;Uintersectionplantprior;sourceindependentUonEyeconflictpreserved.',pilot=dict(seeds_base=1246008100000,languages=['EN','FI'],rung=20,cap=600,criterion='Samepredeclared20%and0.1sselected-leaftimedifference,orstatus/depthchange. All4outputssealed+pushedbeforeanyanswers.'),tail=dict(seeds_base=1246008200000,rungs=[12,0],plants=4,nulls=2,arms=['baseline','lookahead'],cap=600,one_change='Sameexacttwooutputlookahead; unchangedmodel/sourceprior/scorealgorithm/budget/rendering/successrule. Newsourcebooksandnewseedscommonacrossarms.'),stage3_end='2026-11-10T09:07:47.098311+00:00',tail_deadline=(START+datetime.timedelta(hours=3,minutes=38)).isoformat(),success='>=1007/1027characterspluslegalfullkeyexactreencryptioncertifiesresidual; strictglobalXYZseparate;>=3/4and0readablenullsrequired. Noactualrunfroma2plantpilot.',source_qualification='FourreplacementFIproseworks,includingstandalonenarratives; noPGcrossaliasesonparent/usedchapters, none of their exactWS/titleIDs reserved. FouroriginalENworksretained. Originalsourcecollisionswithdrawfreshnessonly,nevereraseoldoutput.'))
 checkpoint('EXTRATIES1246 freeze prospective source-corrected paired pilot and one-change tail')
def pilot():
 rows=[]
 for i,lang in enumerate(('EN','FI')):
  a=freshplant('U',1246008100000+i,lang,book_index=i);es=[makefresh(f'fresh_pilot_{i}_{law}',a['seed'],lang,law,20,truth=a)for law in ('D','S3')];rows+=batch(es)
 dump('FRESH_PILOT_SEAL1246',dict(utc=utc(),rows=rows,all_answers_unopened=True));checkpoint('EXTRATIES1246 seal all fresh-book paired pilot outputs before grading');gg=[grade(e)for e in rows];changed=[]
 for i in range(2):
  a,b=gg[2*i:2*i+2];ta=a.get('selected_seconds');tb=b.get('selected_seconds');tim=ta is not None and tb is not None and abs(ta-tb)>=.1 and abs(ta-tb)>=.2*max(ta,tb);changed.append(a['status']!=b['status']or sum(a.get('partial_positions',[a['max_cells']]))!=sum(b.get('partial_positions',[b['max_cells']]))or bool(tim))
 verdict='POWER_MEASURABLE'if any(changed)else'UNPOWERED_TIES';dump('FRESH_PILOT1246',dict(utc=utc(),rows=gg,measurable=changed,verdict=verdict,fresh_sources=True));checkpoint('EXTRATIES1246 grade fresh-book paired pilot '+verdict)
 # A fresh replacement pilot does not reset the original75minute clock.
 clock('fresh_pilot_end');remaining=(datetime.datetime.fromisoformat('2026-11-10T09:07:47.098311+00:00')-datetime.datetime.now(datetime.timezone.utc)).total_seconds();dump('FRESH_LADDER_DISPOSITION1246',dict(utc=utc(),pilot=verdict,remaining_original_stage3_seconds=remaining,status='UNRUN_PILOT_CONDITION'if verdict=='UNPOWERED_TIES'else'UNRUN_STAGE_TIME_LIMIT',reason='Stopcondition'if verdict=='UNPOWERED_TIES'else'Nofull600s+20slaunchfitsoriginal75minstage; replacementdoesnotextendbudget.',owner=0,strict=0,completed=0,planned_calls=48));assert verdict=='UNPOWERED_TIES'or remaining<620,'Freshpilotpowersandtimeallowsladder: runitbeforetail'
def tail():
 clock('fresh_tail_start');deadline=datetime.datetime.fromisoformat(load(R/'FRESH_FREEZE1246.json')['tail_deadline'])
 for rungname,rung in [('OT12',12),('R',0)]:
  truths=[freshplant('U',1246008200000+(100000 if rung==0 else 0)+i,lang,book_index=i%2)for i,lang in enumerate(('EN','EN','FI','FI'))]
  for j,i in enumerate((0,2)):
   t=dict(truths[i]);t['ct'],cert=shuffle(t['ct'],1246008290000+(100000 if rung==0 else 0)+j,'shuffle');t['null_certificate']=cert;truths.append(t)
  planned=[makefresh(f'fresh_tail_{rungname}_{i}_{arm}',a['seed'],a['language'],'D',rung,truth=a,arm=arm,null=i>=4)for i,a in enumerate(truths)for arm in ('baseline','lookahead')];rows=[];unrun=[]
  for start in range(0,len(planned),2):
   if datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(seconds=620)>deadline:unrun=[{k:e[k]for k in ('label','arm','null','rung')}for e in planned[start:]];break
   rows+=batch(planned[start:start+2]);dump('FRESH_TAIL_PROGRESS1246',dict(utc=utc(),rung=rungname,rows=rows,answers_unopened=True))
  dump(f'FRESH_TAIL_{rungname}_SEAL1246',dict(utc=utc(),rows=rows,unrun=unrun));checkpoint(f'EXTRATIES1246 seal fresh-book{rungname}paired tail before grade');gg=[]
  for e in rows:g=grade(e);g['arm']=e['arm'];gg.append(g)
  arms=[]
  for arm in ('baseline','lookahead'):
   pp=[g for g in gg if g['arm']==arm and not g['null']];nn=[g for g in gg if g['arm']==arm and g['null']];arms.append(dict(arm=arm,plants=len(pp),nulls=len(nn),owner=sum(g['owner']for g in pp),strict=sum(g['strict']for g in pp),exact=sum(g['exact']for g in pp),readable_nulls=sum(g['readable']for g in nn),powered=len(pp)==4 and sum(g['owner']for g in pp)>=3 and len(nn)==2 and not any(g['readable']for g in nn)))
  dump(f'FRESH_TAIL_{rungname}_GRADES1246',dict(utc=utc(),rows=gg,arms=arms,unrun=unrun,fresh_book_credit=True));checkpoint(f'EXTRATIES1246 grade fresh-book{rungname}paired tail')
  if any(a['powered']for a in arms):dump('FRESH_TAIL_POWERED1246',dict(utc=utc(),rung=rungname,arms=arms));return
if __name__=='__main__':globals()[__import__('sys').argv[1]]()
