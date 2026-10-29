from run import *
def main():
 clock('main before');checkpins();qs,ss=gen('main',146100000,128);a=[s for s in ss if s['id']=='BASE'];b=[s for s in ss if s['id']=='MIX'];A=[q for q in qs if q['id']=='BASE'];B=[q for q in qs if q['id']=='MIX'];assert all(x['trial']==y['trial'] and x['key']==y['key'] for x,y in zip(A,B))
 diff=[y['shape']-x['shape'] for x,y in zip(a,b)]; rng=random.Random(146190001);boots=sorted(statistics.mean(rng.choices(diff,k=128)) for _ in range(9999));ca=cell(a);cb=cell(b)
 def interval(xs,v):
  z=sorted(xs);return [z[3],z[124]],z[3]<=v<=z[124]
 for cell_,scores in [(ca,a),(cb,b)]:
  cell_['S2_interval'],cell_['S2_inside']=interval([s['S2'] for s in scores],66);cell_['E8_interval'],cell_['E8_inside']=interval([s['E8'] for s in scores if s['E8'] is not None],.227);cell_['shape_interval'],cell_['shape_inside']=interval([s['shape'] for s in scores],shape.EYE['shape']);cell_['JOINT']=cell_['card']['pass'] and cell_['S2_inside'];cell_['candidate']=cell_['onset_shape']>=3 and cell_['JOINT'] and cell_['E8_inside'] and cell_['shape_inside']
  cell_['exact_15_66_onset']=sum(s['b']>=110.904 and s['C6']>=32.5091324 and s['S2']<=66 and s['E8'] is not None and s['E8']<=15/66 for s in scores)
 for s in ss:assert s['E8'] is not None
 changed=sum(x['edits']!=y['edits'] for x,y in zip(A,B));rng=random.Random(146190002); checks=[]
 for group,sg in [(A,a),(B,b)]:
  for i in rng.sample(range(128),16):audit(group[i],sg[i]);checks.append({'id':group[i]['id'],'trial':group[i]['trial']})
 replayidx=rng.sample(range(len(qs)),8);old=[qs[i] for i in replayidx];jobs=[{k:q[k] for k in ['id','trial','m','level','c','stage','rate']} for q in old];(G/'replay_jobs.json').write_text(json.dumps(jobs));node('worker.cjs',['normal',G/'replay_jobs.json',G/'replay_packets.jsonl',time.time()+600],'replay',600);assert rows(G/'replay_packets.jsonl')==old
 node('mixture_audit.cjs',[G/'main_packets.jsonl'], 'mixture_audit',600);az=read(G/'mixture_audit.log')
 out={'utc':now().isoformat(),'BASE':ca,'MIX':cb,'paired_mean_D66_difference':statistics.mean(diff),'bootstrap_trial_cluster_interval_95':[boots[249],boots[9749]],'changed_accepted_plans':changed,'rate_strata':{str(r):cell([s for s in b if s['rate']==r]) for r in [0,3,30] if any(s['rate']==r for s in b)},'language_strata':{lang:{arm:cell([s for s in ss if s['language']==lang and s['id']==arm]) for arm in ['BASE','MIX']} for lang in ['en','fi']},'audit':az}
 save('MAIN.json',out);save('VALIDATION.json',{'status':'PASS','utc':now().isoformat(),'independent_rescores':checks,'seed_replays':len(old),'replay_exact':True});clock('main validation complete')
if __name__=='__main__':main()
