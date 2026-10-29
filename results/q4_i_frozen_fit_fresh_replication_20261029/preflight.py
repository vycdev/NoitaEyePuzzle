import json, hashlib, pathlib, datetime, collections
from fractions import Fraction as F
O=pathlib.Path(__file__).resolve().parent
old=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/copy_graph_source_transfer_20261029')
def load(p): return json.loads(p.read_text())
def pin(p):
 b=p.read_bytes(); return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
names=['PROTOCOL.json','INPUTS.json','ACCESS.json','SELECTION.json','FREEZE.json','CLOSED_OUTPUTS.json','GENERATED_MANIFEST.json','RESULTS.json']
inputs={n:load(old/n) for n in names}
for e in inputs['INPUTS.json']['files']:
 p=pathlib.Path(e['path']); assert pin(p)==e
for name in ['production_scores.jsonl','production_packets.jsonl']:
 e=next(x for x in inputs['GENERATED_MANIFEST.json']['files'] if x['path']=='generated/'+name); p=old/e['path']; assert pin(p)['sha256']==e['sha256'] and p.stat().st_size==e['bytes']
qs=[json.loads(l) for l in (old/'generated/production_scores.jsonl').open()]; train=[q for q in qs if q['split']=='train' and q['condition']=='I' and q['id']=='Q4'];assert len(train)==192 and len({q['group'] for q in train})==32
# Independent weighted max-min characterization, with rank ties pooled.
pool=collections.defaultdict(list)
for q in train: pool[q['score']['rank']].append(q['c'])
xs=sorted(pool); ss=[0];nn=[0]
for x in xs:ss.append(ss[-1]+sum(pool[x]));nn.append(nn[-1]+len(pool[x]))
knots=[]
for i,x in enumerate(xs):
 y=max(min(F(ss[b+1]-ss[a],10*(nn[b+1]-nn[a])) for b in range(i,len(xs))) for a in range(i+1));knots.append([x,str(y.numerator)+'/'+str(y.denominator)])
assert knots==inputs['RESULTS.json']['models']['Q4']['knots']
access=inputs['ACCESS.json']['read_exact']+[str(old/n) for n in names]+[str(old/'generated/production_scores.jsonl'),str(old/'generated/production_packets.jsonl')]
(O/'ACCESS.json').write_text(json.dumps({'read_exact':sorted(set(access)), 'scientific_input_authorization':'Owner task explicitly authorizes step 241 models.Q4 as fixed scientific input; training rows only reconstruct it. Historical aggregate outcomes known; informed prospective replication.', 'source_clones':'read only','forbidden':'Eye inputs, private fixture, prohibited steps, broad traversal'},indent=2)+'\n')
(O/'INPUTS.json').write_text(json.dumps({'step241_files':[pin(old/n) for n in names], 'training_scores':pin(old/'generated/production_scores.jsonl'),'saved_packets':pin(old/'generated/production_packets.jsonl'),'original_pins_checked':len(inputs['INPUTS.json']['files']),'training_rows':len(train),'training_groups':32,'independent_max_min_knots':len(knots),'curve_match':True},indent=2)+'\n')
(O/'PROTOCOL.json').write_text(json.dumps({'namespace':266000000,'synthetic_only':True,'old_curve_authorized':True,'knots':knots,'curve':'step241 models.Q4, independent condition I training only','quotas':[0,103,205,308,411,514],'labels':['0/10','1/10','2/10','3/10','4/10','5/10'],'prediction':'exact rational linear interpolation, endpoint clamp; nearest label ties down; inclusive error <=7/100','primary':'at least 26/32 at each 0.2, 0.3, 0.4','selection':'20 per language without replacement; first four each pilot, remaining 16 each main','streams':'separately tagged plan selection, independent-window, copy topology, TC-key and secondary-key','source':'condition I frozen mandatory opening/fork skeleton, independent natural suffix per body, no motif/substitution/BE','topology':'241 24/32/40 disjoint destinations, final truncation, earlier-body DAG and protected opening/fork; quota is added destinations','validation':'all physical, source and BFS; brute detector all pilot and first two per language main, eight main seed replays','intervals':'2000 fixed-seed group bootstrap draws, descriptive conditional on source library and fixed curve','seal':'all closed outputs before comparison to step241 heldout','no_inference':['Eye estimate','source-law exclusion','family weight','bits saved','recovery-gate credit']},indent=2)+'\n')
print('PASS: authenticated',len(inputs['INPUTS.json']['files']),'pins; independently reconstructed',len(knots),'knots')
