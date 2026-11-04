"""Frozen development pricing; no gate credit and no Eye input."""
from fr1022_common import *
from fr1022_controls import verify

def fixed_input(j,name,cap=300,domains=None):
 A=30;args=[83,A,9,A,cap,10000,0,0,-1,28]
 for d in(domains or[list(range(A)),list(range(A)),[0],[0]]):args+=[len(d)]+d
 args += [-1]*83
 for ct,k in zip(j['ct'],j['known']):args += [len(ct),len(k)]+ct+k
 ip=G/'inputs'/f'{name}.in';assert not ip.exists();ip.write_text(' '.join(map(str,args))+'\n');return ip

def freeze():
 clock('stage2_freeze');cs=read(R/'CONTROLS1022.json')['surviving'];jobs=read(OG/'GATE_A30_jobs.json');truths={i:read(OG/'answers'/f'GATE_A30_{i}.json')['hidden_index']for i in range(4)}
 positives=[next(j for j in jobs if j['tag']==f'p{i}'and j['index']==truths[i])for i in range(4)]
 oldneg=[r['name']for r in read(OG/'GATE_A30_rows.json')];pool=[j for j in jobs if(j['tag']!=f'p{j["plant"]}'or j['index']!=truths[j['plant']])and j['name']not in oldneg]
 negatives=[next(j for j in jobs if j['name']==n)for n in oldneg]+random.Random(1022100000).sample(pool,17)
 p=dict(variants=cs,baseline='unchanged byte-pinned1017consumer',cap_seconds=300,positive_names=[j['name']for j in positives],negative_names=[j['name']for j in negatives],profile=dict(A=27,book=78723,keyword=[25,7],cap_seconds=30),selection='minimum projected total seconds = sum(4 positive wallseconds)+248*mean(20 negative wallseconds)+measured development preparation seconds; ties exact then R,J,RJ; censored or nonempty negative means infinity; at least2/4truth recoveries within300seconds and projection<=2700 required',preparation='rebuild exposed1017Finnish packets and 8matched nulls once with their frozen books and seeds; common cost charged to each variant',pilot_development_only=True,gate_credit=False,engine_sha256={v:sha(G/f'engine_{v}')for v in cs},source_sha256=sha(ROOT/'scripts/fr1022_relation.cpp'),build_sha256=sha(R/'BUILD1022.json'),input_order='20 negatives then four positives then one restricted profile, serial by baseline/R/J/RJ',stage_deadline_awake_seconds=6000)
 write(G/'PILOT_JOBS1022.json',dict(positives=positives,negatives=negatives));write(R/'PRUNE1022.json',p)

def run():
 clock('stage2_pilot_start');f=read(R/'PRUNE1022.json');assert sha(ROOT/'scripts/fr1022_relation.cpp')==f['source_sha256'];jobs=read(G/'PILOT_JOBS1022.json');results=[]
 for v in ['BASE']+f['variants']:
  calls=[]
  for kind in ['negatives','positives']:
   for i,j in enumerate(jobs[kind]):
    assert elapsed()+315<6000,'Stage2time limit';check(315)
    name=f'P_{v}_{kind}_{i:02}';ip=fixed_input(j,name);s,hs=execute(name,ip,variant=v,A=30);verify(hs,ip,30)
    correct=None;truth=False
    if kind=='positives':
     ans=read(OG/'answers'/f'GATE_A30_{j["plant"]}.json');truth=any(h['text']==ans['text']for h in hs);correct=max([sum(a==b for x,y in zip(h['text'],ans['text'])for a,b in zip(x,y))for h in hs],default=0)
    calls.append(dict(kind=kind,job=j['name'],truth_recovered=truth,correct=correct,**s));write(G/f'PILOT_{v}_rows.json',calls)
  # Isolate only the identified hard keyword, at the same30s diagnostic cap.
  z=(OG/'inputs/PROFILE78723.in').read_text().split();ix=10;end=ix
  for k in range(4):n=int(z[end]);end+=n+1
  z[4]='30';z=z[:ix]+['1','25','1','7','1','0','1','0']+z[end:];ip=G/'inputs'/f'P_{v}_PROFILE.in';ip.write_text(' '.join(z)+'\n');s,hs=execute(f'P_{v}_PROFILE',ip,variant=v,A=27,cap=30);verify(hs,ip,27)
  neg=[s for s in calls if s['kind']=='negatives'];pos=[s for s in calls if s['kind']=='positives'];valid=all(s['exhaustive']and s['hits']==0 for s in neg)
  projected=sum(s['wall_seconds']for s in pos)+248*sum(s['wall_seconds']for s in neg)/len(neg)
  results.append(dict(variant=v,calls=len(calls),negative_calls=len(neg),negative_empty=sum(s['exhaustive']and s['hits']==0 for s in neg),negative_caps=sum(not s['exhaustive']for s in neg),positive_truths=sum(s['truth_recovered']for s in pos),positive_correct=[s['correct']for s in pos],positive_caps=sum(not s['exhaustive']for s in pos),negative_mean_seconds=sum(s['wall_seconds']for s in neg)/len(neg),negative_mean_nodes=sum(s['nodes']for s in neg)/len(neg),positive_seconds=[s['wall_seconds']for s in pos],search_projected_seconds=projected if valid else None,profile=s))
  write(R/'PILOT1022.json',dict(results=results,development_only=True));clock('stage2_pilot_variant_done',variant=v,projected_search_seconds=projected,truths=sum(s['truth_recovered']for s in pos))
 clock('stage2_search_done')
if __name__=='__main__':
 if sys.argv[1]=='freeze':freeze()
 else:run()
