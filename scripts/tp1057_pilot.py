"""Frozen24stream tied/untied pilot, sealed outputs before answer grading."""
from tp1057_run import *
from tp1057_plants import choose,prepare
from tp1057_ties import measure,ties

def freeze():
 clock('pilot_freeze_before');assert read(R/'CONTROLS1057.json')['status']=='PASS';assert read(R/'VISIBILITY1057.json')['chosen_margin']==0
 paths=[ROOT/'scripts'/n for n in ['tp1057_engine.cpp','tp1057_run.py','tp1057_pilot.py','tp1057_plants.py','tp1057_ties.py','rt1052_physical.py','gr1029_helpers.py','m76_1025_null.cpp','a27_eye947_detect759.cpp']]
 write(R/'PILOT_FREEZE1057.json',dict(frozen_before_pilot_sources_and_plants=True,arms=['P1_48','TIED_48','TIED_0'],plants=4,nulls=4,margin=0,information=dict(P1_48=SHAPE,TIED_48=SHAPE,TIED_0=[0]*9),cap_per_arm_seconds=300,shares=dict(anneal=60,LDS=240),root_order='All729A4A27roots ranked by own ciphertext1048histogram, no cut. P1annealer can consume its stage cap at the first surviving root; capped remainder UNKNOWN.',hard_soft_rule='TIED_48andTIED_0use HARDif allparentdetectorpairs100percenttrue, otherwiseSOFT. Null modes follow parent; nulltiesfromownciphertext. All-hit sixlettertrim unchanged.',soft_penalty_per_disagreement=6,openings='Ciphertextidenticalprefixes impose sharedplaintext equalities withoutlettervalues.',selection='First exact legal complete witness only; score never accepts.',success_rule=read(R/'PROTOCOL1057.json')['success'],ties_gain='A tiedarm passes3of4ownergrades with zero ownnull emissions while untieddoesnotpass.',seed_streams=dict(source='1057400000+i',key='1057410000+i',null='1057420000+i',search='1057430000+i identicalacrossarms'),separation='Inputs haveciphertext, allowedcribs, ties, rootorder, unknownnames, publicdomains/caps and searchseed only. No source/key seeds, answers or sourcepath to nativeconsumer. Sameexecutor procedural separation, noOSblindingclaim.',source_law=read(R/'PROTOCOL1057.json')['builder'],controls=pin(R/'CONTROLS1057.json'),build=pin(R/'BUILD1057.json'),files=[pin(p)for p in paths],stage2_stop_minutes=120))
 clock('pilot_freeze_checkpoint')

def null_builder():
 ns=dict(ROOT=ROOT,G=G,L=L,SHAPE=OPEN,C=C,collections=collections,itertools=itertools,lcp=lcp,subprocess=subprocess,pin=pin)
 definitions(ROOT/'scripts/rt1023_nulls.py',{'Hit','arr','pattern'},ns);ns['ctx']=dict(ns)
 node=next(n for n in ast.parse((ROOT/'scripts/gr1029_helpers.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name=='make_null');src=ast.unparse(node).replace('null1029.dylib','null1057.dylib').replace('set(cf) == set(range(83))','set(cf) == set(flat)');exec(compile(src,'unchanged_structural_null1057','exec'),ns);return ns['make_null']

def generate():
 clock('pilot_generation_before');f=read(R/'PILOT_FREEZE1057.json');books=prepare('pilot');make_null=null_builder();cases=[]
 for i in range(4):
  text,source=choose(books,1057400000+i,0);rng=random.Random(1057410000+i);w=[rng.randrange(27),rng.randrange(27),0,0];q=list(range(83));rng.shuffle(q);ct=encrypt(w,q,text,27);framing(ct);parent_t,m=measure(ct,text);mode=1 if m['false_pairs']==0 else 2
  ap=G/f'answers/pilot{i}.json';write(ap,dict(w=w,q=q,text=text,source=source));null,certificate=make_null(ct,1057420000+i)
  for kind,cipher in [('plant',ct),('null',null)]:
   name=f'pilot_{kind}{i}';ip=G/f'inputs/{name}.json';write(ip,dict(n=83,a=27,ct=cipher,cr=[row[:n]for row,n in zip(text,SHAPE)],seed=1057430000+i,cap=300));t=parent_t if kind=='plant'else ties(cipher);tp=G/f'inputs/{name}_ties.json';write(tp,t);order,scores=score_order(cipher);rp=G/f'inputs/{name}_order.json';write(rp,dict(order=order,scores=scores));case=dict(name=name,kind=kind,case=i,packet=pin(ip),ties=pin(tp),order=pin(rp),mode=mode,parent_visibility=m if kind=='plant'else None)
   if kind=='plant':case['answer']=pin(ap)
   else:cp=G/f'inputs/{name}_certificate.json';write(cp,certificate);case['certificate']=pin(cp)
   cases.append(case)
  write(R/'PILOT_INPUT_SEAL1057.json',dict(cases=cases,before_any_search=True,procedural_separation=True));clock('pilot_case_checkpoint',case=i,tied_mode=mode)
 clock('pilot_generation_checkpoint',plants=4,nulls=4)

def run():
 clock('pilot_search_before');f=read(R/'PILOT_FREEZE1057.json')
 for p in f['files']:assert sha(p['path'])==p['sha256'],p['path']
 cases=read(R/'PILOT_INPUT_SEAL1057.json')['cases'];streams=[]
 for kind in ['null','plant']:
  for c in [v for v in cases if v['kind']==kind]:
   for arm in f['arms']:
    elapsed=clock('pilot_call_before',case=c['name'],arm=arm)
    if elapsed+5.5>=120:
     write(R/'PILOT_TIME_STOP1057.json',dict(reason='FrozenStage2twohourdeadline doesnot allow next300secondcall.',completed_streams=len(streams),planned_streams=24));seal(streams,False);return
    p=read(c['packet']['path']);p['cr']=[[]for _ in p['ct']]if arm=='TIED_0'else p['cr'];mode=0 if arm=='P1_48'else c['mode'];pairs=[]if arm=='P1_48'else read(c['ties']['path'])['pairs'];order=read(c['order']['path'])['order'];stages=portfolio(c['name']+'_'+arm,p,mode,pairs,order);streams.append(dict(case=c['name'],kind=kind,arm=arm,mode=mode,stages=stages,packet=c['packet'],permitted_crib_shape=[len(r)for r in p['cr']]));write(G/'pilot_progress.json',streams)
 seal(streams,True)

def seal(streams,complete):
 write(R/'PILOT_OUTPUT_SEAL1057.json',dict(status='ALL24STREAMS_SEALED_BEFORE_GRADING'if complete else'PARTIAL_OUTPUTS_SEALED_TIME_LIMIT',complete=complete,utc=dt.datetime.now(dt.timezone.utc).isoformat(),streams=streams,answers_compared=False));clock('pilot_outputs_sealed',streams=len(streams),complete=complete)

def grade_all():
 clock('pilot_grading_before');seal=read(R/'PILOT_OUTPUT_SEAL1057.json');cases={c['name']:c for c in read(R/'PILOT_INPUT_SEAL1057.json')['cases']};rows=[];anatomy=[]
 for stream in seal['streams']:
  c=cases[stream['case']];p=read(c['packet']['path']);p['cr']=[[]for _ in p['ct']]if stream['arm']=='TIED_0'else p['cr'];outs=[]
  for st in stream['stages']:
   assert sha(st['output']['path'])==st['output']['sha256'];outs += [json.loads(s)for s in Path(st['output']['path']).read_text().splitlines()]
  hs=[r for r in outs if r['type']=='witness'];row=dict(case=stream['case'],kind=stream['kind'],arm=stream['arm'],mode=stream['mode'],emissions=len(hs),owner_pass=False,correct=0,total=1027,statuses=[s['summary']['status']for s in stream['stages']])
  for h in hs:
   text=decode_legal(h['keyword'],h['q'],p['ct'],p['cr'],27);assert text is not None and encrypt(h['keyword'],h['q'],text,27)==p['ct'];h['text']=text
  if c['kind']=='plant':
   ans=read(c['answer']['path']);assert encrypt(ans['w'],ans['q'],ans['text'],27)==p['ct'];correct=sum(a==b for aa,bb in zip(hs[0]['text'],ans['text'])for a,b in zip(aa,bb))if hs else 0
   row.update(correct=correct,exact=correct==1027,owner_pass=bool(hs)and correct>=1007,equivalence_certified=bool(hs),nine_body_reencryption=bool(hs))
   rootrows=[r for r in outs if r['type']=='root'];truevisits=[r for r in rootrows if r['keyword']==ans['w']and r['legal']];forced=truevisits[0]if truevisits else None
   best=max([s['summary']for s in stream['stages']],key=lambda z:z['best_fitness']);bestq=best['best_q'];bound=[v for v,x in enumerate(bestq)if x>=0];order=read(c['order']['path']);rid=ans['w'][0]*27+ans['w'][1]
   anatomy.append(dict(case=c['name'],arm=stream['arm'],true_root=ans['w'],true_root_rank=order['order'].index(rid)+1,root_found=bool(truevisits),root_visits=len(rootrows),root_forced_bound=forced['bound']if forced else None,root_forced_bound_right=sum(v>=0 and v==ans['q'][i]for i,v in enumerate(forced['q']))if forced else None,root_forced_unbound=83-forced['bound']if forced else None,best_keyword=best.get('best_keyword'),best_keyword_correct=best.get('best_keyword')==ans['w'],selected_names_bound=len(bound),selected_names_bound_right=sum(bestq[i]==ans['q'][i]for i in bound),selected_names_unbound=83-len(bound),best_depth=best['best_prefix_depth'],names_caveat='Fullannealingcompletion has83assigned names evenwhenphysicalsuffixinvalid; rawchartnames meaningfulagainstplanted only at correctroot. rootforced counts are compulsorybindings.',emissions=len(hs)))
  rows.append(row)
 arms={}
 for a in ['P1_48','TIED_48','TIED_0']:
  pos=[r for r in rows if r['arm']==a and r['kind']=='plant'];neg=[r for r in rows if r['arm']==a and r['kind']=='null'];count=sum(r['owner_pass']for r in pos);nulls=sum(r['emissions']for r in neg);arms[a]=dict(owner_passes=count,exact=sum(r.get('exact',False)for r in pos),plant_trials=len(pos),null_trials=len(neg),null_emissions=nulls,passes=seal['complete']and len(pos)==4 and len(neg)==4 and count>=3 and nulls==0)
 tiedpass=any(arms[a]['passes']for a in ['TIED_48','TIED_0']);gain=tiedpass and not arms['P1_48']['passes'];verdict='TIES_GAIN'if gain else'TIES_PASS_NO_INCREMENT'if tiedpass else'TIES_NO_GAIN'if seal['complete']else'INCOMPLETE_STAGE2_TIME_LIMIT'
 write(R/'PILOT1057.json',dict(status=verdict,arms=arms,rows=rows,complete=seal['complete'],gate_admitted=tiedpass,owner_gate_credit=0,output_seal=pin(R/'PILOT_OUTPUT_SEAL1057.json')));write(R/'ANATOMY1057.json',dict(rows=anatomy));clock('stage2_checkpoint',status=verdict,arms=arms)
if __name__=='__main__':globals()[sys.argv[1]]()
