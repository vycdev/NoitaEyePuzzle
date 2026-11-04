"""Frozen two-plant 1x development power pilot; no Eye inputs."""
from mo1003_common import *
from mo1003_controls import extra,verify

def choose(ct,pairs,crib):
 off=list(itertools.accumulate([0]+list(map(len,ct))))[:-1];parent=list(range(sum(map(len,ct))))
 def root(i):
  while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
  return i
 for b,s,c,t,n in pairs:
  for j in range(n):parent[root(off[c]+t+j)]=root(off[b]+s+j)
 sizes=collections.Counter(root(i)for i in range(len(parent)));candidates=[]
 for b,s,c,t,n in pairs:
  for body,start in [(b,s),(c,t)]:
   mult=sum(sizes[root(off[body]+start+j)]for j in range(n));rich=n-len(set(ct[body][start:start+n]));gap=max(0,start-len(crib[body]))
   candidates.append(dict(body=body,start=start,length=n,class_weight=mult,repeat_strength=rich,uncribbed_bridge=gap,score=[mult,rich,-gap,n,-body,-start]))
 return max(candidates,key=lambda x:x['score']),candidates

def main():
 clock('stage3_pilot_begin');assert read(R/'CONTROLS1003.json')['passed']
 v3=next(x for x in read(S995/'PILOT995.json')['variants']if x['variant']==3)['rows']
 baseline=read(S995/'WALL995.json')['rows'];jobs=[];source=[]
 for i in range(2):
  ip=S995/f'generated/inputs/anatomy_p{i}.in';p=parse(ip,'995');assert all(len(d)==1 for d in p['domains'])and sum(map(len,p['crib']))==151
  answer=read(S981/f'generated/answers/ladder2_{i}.json');pairs=answer['source']['pairs'];assert len(pairs)==18
  seed,options=choose(p['ct'],pairs,p['crib']);name=f'pilot_middle_p{i}'
  ex=extra(seed['body'],seed['start'],seed['length'],pairs)
  write(G/'inputs'/(name+'_metadata.json'),dict(seed=seed,pairs=pairs,keyword=[d[0]for d in p['domains']],historical_input_sha256=sha(ip)))
  jobs.append(dict(name=name,packet=p,engine=G/'engine',table='-',cap=300,extra=ex))
  source.append(dict(plant=i,input=str(ip),input_sha256=sha(ip),seed=seed,all_seed_options=options,v3=v3[i],baseline=next(x for x in baseline if x['name']==f'anatomy_p{i}')))
 freeze=dict(model='CL exact per-letter permutation law, free83card naming, A27',framing='995true-keyword1x developmental plants0and1; all18planted copy equalities',seed_rule='maximum sum of copy-class multiplicities, then repeat strength, then shortest uncribbed bridge, length, body, position',cap_seconds=300,workers=2,engine_source_sha256=sha(ROOT/'scripts/mo1003_engine.cpp'),engine_sha256=sha(G/'engine'),selection='whole exact census with planted witness for MIDDLE_OPENS',stop='If neither exhausts and V3_nodes/middle_nodes<10 for both, MIDDLE_SAME_WALL. Raw node units differ; no completion-speed inference from capped node counts.',sources=source,owner_gate=False,eye_inputs=False)
 write(R/'PILOT_FREEZE1003.json',freeze)
 results=parallel(jobs)
 write(R/'PILOT_OUTPUT_SEAL1003.json',dict(rows=[dict(name=s['name'],sha256=s['output_sha256'])for hs,s in results],utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 grades=[]
 for i,(hs,s)in enumerate(results):
  p=jobs[i]['packet'];ans=read(S981/f'generated/answers/ladder2_{i}.json');pairs=ans['source']['pairs'];characters=verify(hs,p,'CL',pairs)
  exact=any(h['text']==ans['source']['plaintext']and h['w']==ans['w']for h in hs)
  if s['exhaustive']:assert exact,'FAILED_CONTROL omitted planted witness'
  grades.append(dict(plant=i,status=s['status'],exact_witness=exact,middle_opens=s['exhaustive']and exact,nodes=s['nodes'],v3_nodes=source[i]['v3']['nodes'],v3_nodes_over_middle=source[i]['v3']['nodes']/max(1,s['nodes']),baseline_nodes=source[i]['baseline']['nodes'],baseline_nodes_over_middle=source[i]['baseline']['nodes']/max(1,s['nodes']),wall_seconds=s['wall_seconds'],seed=source[i]['seed'],stage_nodes=s['stage_nodes'],seed_completions=s['seed_completions'],reset_connections=s['reset_connections'],physical_witness_characters=characters,most_frequent_seed_position=max(range(len(s['seed_branch_positions'])),key=lambda k:s['seed_branch_positions'][k]),most_frequent_bound_naming=max(range(len(s['bound_naming_sizes'])),key=lambda k:s['bound_naming_sizes'][k])))
 opens=any(g['middle_opens']for g in grades);same=not opens and all(g['v3_nodes_over_middle']<10 for g in grades)
 label='MIDDLE_SAME_WALL'if same else'MIDDLE_OPENS'if opens else'MIDDLE_NODE_DROP'
 write(R/'PILOT1003.json',dict(label=label,rows=grades,gate_credit=0,comparison_caveat='V3nodes are complete CP naming proposals; middle nodes are partial local naming/letter states. They are disclosed separately and are not comparable measures of completed search work. Each plant is MIDDLE_OPENS only if its true-keyword census exhausts with the correct witness within300s.'))
 if same:
  write(R/'STAGE_DECISION1003.json',dict(label=label,ladder='NOT_RUN_BINDING_PILOT_STOP',cells={f'A{a}_{rung}':'NOT_RUN_BINDING_PILOT_STOP'for a in [27,30]for rung in ['1x','0.5x','0x']},L_star=None,gate='NOT_RUN_PREREQUISITE_FAILED',gate_plants=0,eye='NOT_RUN_NO_GATE',eye_parent_nulls=0,eye_runs=0,reason='Neither middle-out true-keyword subtree exhausted; no tenfold reduction against recordedV3node counts. This is a solver power stop, not a cipher exclusion.'))
 clock('stage3_pilot_complete',label=label)
if __name__=='__main__':main()
