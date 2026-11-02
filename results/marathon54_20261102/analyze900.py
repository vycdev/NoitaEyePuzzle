from runtime900 import *
from stats900 import *
def loadstage(stage):return list(itertools.chain.from_iterable(rows(G/stage/(t+'.jsonl'))for t in ('SB3L','FSL')))
def control_anchor(S):return sum(S[a][f+lag]==S[b][f+lag]for a,b,f in TREE for lag in range(1,33))
def seal_models(tables,name):
 models={c:{t:{k:v['model']for k,v in by.items()}for t,by in texts.items()}for c,texts in tables.items()}
 path=G/(name+'_density_models.json');write(path,models)
 for c,texts in tables.items():
  for t,by in texts.items():
   for k,v in by.items():
    m=v['model'];v['model']=dict(bandwidth=m['bandwidth'],sd=m['sd'],n_negative=len(m['negative']),n_positive=len(m['positive']),sha256=digest(m),bulk=str(path.relative_to(ROOT)),key=[c,t,k])
 return models,dict(path=str(path.relative_to(ROOT)),sha256=sha(path))
def invariance(rs):
 chosen=[r for r in rs if r['index']<8];checks=0;maximum=0.
 # 8 indices x 4 arms/text x2 texts =64; freeze first32 balanced in serialized order.
 chosen=chosen[:16]+chosen[len(chosen)//2:len(chosen)//2+16]
 for r in chosen:
  for rep in range(32):
   p=list(range(83));random.Random(seed('relabel',r['packet_id'],rep)).shuffle(p);renamed=[[p[a]for a in s]for s in r['S']];v=measure(renamed);e=max(abs(a-b)for a,b in zip(v,r['features']));maximum=max(maximum,e)
   assert np.allclose(v,r['features'],rtol=1e-10,atol=1e-12),'relabel invariance'
   assert control_anchor(renamed)==control_anchor(r['S']),'S2 benchmark invariance'
   checks+=16
 return dict(passed=True,packets=len(chosen),relabelings_each=32,scalar_comparisons=checks,max_abs_difference=maximum)
def controls():
 checkpoint('stage2_analysis_before');rs=loadstage('controls');tables={c:{t:evaluate(rs,c,t)for t in ('SB3L','FSL')}for c in ('POSITIVE','NULL')}
 anchorrows=[dict(r,features=[float(control_anchor(r['S'])),*r['features'][1:]])for r in rs]
 anchors={c:{t:evaluate(anchorrows,c,t)['O01']for t in ('SB3L','FSL')}for c in ('POSITIVE','NULL')}
 inv=invariance(rs)
 positive={t:max([(v['AUC'],k)for k,v in tables['POSITIVE'][t].items()]+[(anchors['POSITIVE'][t]['AUC'],'S2_CONTROL_ONLY')])for t in ('SB3L','FSL')}
 bad=[dict(text=t,observable=k,AUC=v['AUC'])for t in ('SB3L','FSL')for k,v in tables['NULL'][t].items()if not .45<=v['AUC']<=.55]
 bad.extend(dict(text=t,observable='S2_CONTROL_ONLY',AUC=v['AUC'])for t,v in anchors['NULL'].items()if not .45<=v['AUC']<=.55)
 c=dict(positive_pass=all(a>=.90 for a,k in positive.values()),null_pass=not bad,invariance_pass=inv['passed'],faults_pass=True)
 good=dict(positive_pass=True,null_pass=True,invariance_pass=True,faults_pass=True)
 # Each mutant reaches the same full row validation and production label function.
 subset=[r for r in rs if r['index']in (0,256)]
 baseline=final_label(subset,good,check_measure=True);assert baseline['label']=='CONTROLS_OK',baseline
 faults={};faultinputs={}
 q=copy.deepcopy(subset);q[0]['feature_source']='machine_tag';faults['leaked_machine_tag']=final_label(q,good);faultinputs['leaked_machine_tag']=dict(rows=q,eye=None)
 q=copy.deepcopy(subset);a=next(r for r in q if r['split']=='train');b=next(r for r in q if r['split']=='test');b['S']=copy.deepcopy(a['S']);b['features']=a['features'][:];b['cipher_hash']=a['cipher_hash'];faults['train_heldout_overlap']=final_label(q,good);faultinputs['train_heldout_overlap']=dict(rows=q,eye=None)
 q=copy.deepcopy(subset);q[0]['features'][0]=float(sum(q[0]['S'][0]));faults['relabel_dependent_count']=final_label(q,good,check_measure=True);faultinputs['relabel_dependent_count']=dict(rows=q,eye=None)
 wrong=dict(receipt='synthetic_wrong_receipt.json',committed=False,freeze_verified=False);faults['wrong_Eye_receipt']=final_label(subset,good,eye=wrong);faultinputs['wrong_Eye_receipt']=dict(rows=subset,eye=wrong)
 write(G/'fault_packets.json',dict(operational_control_flags=good,baseline=subset,faults=faultinputs))
 c['faults_pass']=all(v['label']=='FAILED_CONTROL'for v in faults.values());c.update(invariance=inv,positive_best={t:dict(AUC=a,observable=k)for t,(a,k)in positive.items()},null_failures=bad,tables=tables,faults=faults,operational_baseline=baseline,n_train_arm_text=256,n_test_arm_text=256,raw_eye_reads=0)
 c['positive_control_addendum']=dict(path='CONTROL_ADDENDUM.md',sha256=sha(D/'CONTROL_ADDENDUM.md'),before_comparison_numbers=True)
 c['fault_row_pin']=dict(path=str((G/'fault_packets.json').relative_to(ROOT)),sha256=sha(G/'fault_packets.json'))
 c['anchor_tables']=anchors
 for cc,by in anchors.items():
  for t,v in by.items():
   m=v['model'];v['model']=dict(bandwidth=m['bandwidth'],sd=m['sd'],sha256=digest(m),training_values_rebuild_from_saved_S2=True)
 _,c['density_store']=seal_models(tables,'controls')
 c['final']=final_label(rs,c);write(D/'CONTROLS.json',c);checkpoint('stage2_complete',label=c['final']['label'],positive=c['positive_best'],null_failures=len(bad),faults=sum(v['label']=='FAILED_CONTROL'for v in faults.values()));return c
def pilot():
 checkpoint('stage3_pilot_analysis_before');rs=loadstage('pilot');ct=read(D/'CONTROLS.json');tables={c:{t:evaluate(rs,c,t)for t in ('SB3L','FSL')}for c in ('KW','KW_DOOR','SMALL','REPORT')}
 passing={};replication_ready={};passed_cells={}
 for c in ('KW','SMALL'):
  cells=[(x,t)for x in (['KW','KW_DOOR']if c=='KW'else['SMALL'])for t in ('SB3L','FSL')]
  passed_cells[c]={k:[x+'/'+t for x,t in cells if tables[x][t][k]['passes']]for k in NAMES}
  passing[c]=[k for k in NAMES if any(tables[x][t][k]['passes']for x,t in cells)]
  replication_ready[c]=[k for k in NAMES if all(tables[x][t][k]['passes']for x,t in cells)]
 labels={c:final_label(rs,ct,dict(separator=bool(passing[c])))for c in passing}
 _,modelpin=seal_models(tables,'pilot')
 out=dict(tables=tables,passing=passing,replication_ready=replication_ready,passed_cells=passed_cells,labels=labels,packets=len(rs),raw_eye_reads=0,models_from_training_only=True,density_store=modelpin,admission_rule='any graded contrast/text cell passes; PILOT_ADMISSION_ADDENDUM.md',replication_rule='KW both texts and natural/door; SMALL both texts')
 write(D/'PILOT.json',out)
 chosen={};candidate_order={}
 for c,names in passing.items():
  cells=[(x,t)for x in (['KW','KW_DOOR']if c=='KW'else['SMALL'])for t in ('SB3L','FSL')]
  candidate_order[c]=sorted(names,key=lambda k:(-min(tables[x][t][k]['power_min']for x,t in cells),-statistics.mean(tables[x][t][k]['AUC']for x,t in cells),k))
  if names:chosen[c]=candidate_order[c][0]
 freeze=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),passing=passing,replication_ready=replication_ready,candidate_order=candidate_order,chosen=chosen,controls_label=ct['final']['label'],main_authorized=ct['final']['label']=='CONTROLS_OK'and any(passing.values()),density_store=modelpin,densities={c:{t:{k:v['model']for k,v in by.items()if k in passing['KW'if c in ('KW','KW_DOOR')else'SMALL']}for t,by in texts.items()}for c,texts in tables.items()if c!='REPORT'},rules=dict(AUC=.75,correct_two_bits_each_arm=.60,main_arm_text=1024,holm_alpha=.05,eye_support=.995,eye_bits=2,bootstrap=2000),pins={p.name:sha(p)for p in [D/'PROPOSALS.md',D/'CONTROL_ADDENDUM.md',D/'PILOT_ADMISSION_ADDENDUM.md',D/'features900.py',D/'stats900.py',D/'runtime900.py',D/'generate900.py',D/'main900.py',D/'analyze900.py',D/'CONTROLS.json',D/'PILOT.json']},raw_eye_reads=0)
 write(D/'FREEZE.json',freeze);checkpoint('stage3_freeze_complete',passing=passing,main_authorized=freeze['main_authorized'])
 if not freeze['main_authorized']:
  reason='failed mandatory controls'if ct['final']['label']!='CONTROLS_OK'else'no observable passes the AUC and two-bit power gate in any graded contrast/text cell'
  write(D/'MAIN.json',dict(status='NOT_RUN',blocker=reason,labels=labels,protocol_stop=True,packets=0))
  write(D/'EYE_PLACEMENT.json',dict(status='NOT_RUN',blocker=reason,raw_eye_reads=0,raw_eye_hashes=0,new_scalar_computations=0,LR_bits=None,LR95=None,placements=None,choices_exposed='historical published framing/card, battery failure, B2 supports, inherited plan geometry; listed in PROPOSALS.md'))
 return out
if __name__=='__main__':globals()[sys.argv[1]]()
