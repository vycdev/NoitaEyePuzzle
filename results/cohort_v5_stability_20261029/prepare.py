import sys,json,collections,itertools,math,pathlib,subprocess
from fractions import Fraction as F
sys.path.insert(0,'results/canonical_saved_card_census_20261029');import counters as C
out=pathlib.Path('results/cohort_v5_stability_20261029');gen=(out/'generated').resolve();base=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/canonical_saved_card_census_20261029/generated')
names=['tc_late_onset|confirm|TB3|none','tc_late_onset|confirm|TB6|none','tc_be3_redteam|confirm|TB3|none','tb3_fresh_shape_marginals|fresh|TB3|none','marathon13|screen|Q4|original']
rows={r['uid']:r for r in map(json.loads,(base/'RESCORED.jsonl').open()) if r['cohort'] in names}
inputs={r['uid']:r['S'] for r in map(json.loads,(base/'census_detector_input.jsonl').open()) if r['uid'] in rows}
hits={r['uid']:r['H'] for r in map(json.loads,(base/'census_detector_output.jsonl').open()) if r['uid'] in rows}
p=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/marathon12_20261029/generated')
o3=[q for q in map(json.loads,(p/'confirm_packets.jsonl').open()) if q['id']=='O3' and q['stage']=='confirm'];scores={q['trial']:q for q in map(json.loads,(p/'confirm_scores.jsonl').open()) if q['id']=='O3' and q.get('stage','confirm')=='confirm'}
assert len(o3)==len(scores)==256 and len({q['trial'] for q in o3})==256
with (gen/'o3_detector_input.jsonl').open('w') as f:
 for q in o3:f.write(json.dumps({'uid':'O3|'+str(q['trial']),'S':q['S']},separators=(',',':'))+'\n')
subprocess.run(['node',str(out/'detector.cjs'),str(gen/'o3_detector_input.jsonl'),str(gen/'o3_detector_output.jsonl')],check=True)
for q in o3:
 s=scores[q['trial']];assert all(q[k]==s[k] for k in ('language','book','source_hash','key_hash'));uid='O3|'+str(q['trial']);v=C.lag_count(q['S']);s.update(v);s['marginals']=C.marginals(v['counts'],v['bin_opportunities']);s.update(uid=uid,cohort='O3');rows[uid]=s;inputs[uid]=q['S']
for d in map(json.loads,(gen/'o3_detector_output.jsonl').open()):hits[d['uid']]=d['H']
assert len(rows)==1408 and rows.keys()==inputs.keys()==hits.keys()
def flat(seq,bins):
 c=collections.Counter(seq);n=sum(c.values());return F(bins*sum(v*v for v in c.values())-n*n,n) if n else None
def rational(S,H):
 masks=[set(range(n)) for n in C.OPEN];both=[x.copy() for x in masks]
 for h in H:both[h['i']].update(range(h['start'],h['end']));both[h['j']].update(range(h['other_start'],h['other_end']))
 def labels(m):return (x for i,s in enumerate(S) for t,x in enumerate(s) if t not in m[i])
 def pairs(m):return ((s[t],s[t+1]) for i,s in enumerate(S) for t in range(len(s)-1) if t not in m[i] and t+1 not in m[i])
 body=[collections.Counter(s[n:]) for s,n in zip(S,C.OPEN)];ns=[len(s)-n for s,n in zip(S,C.OPEN)];N=sum(ns)
 cross=sum(2*(83*body[i][a]-ns[i])*(83*body[j][a]-ns[j]) for i in range(9) for j in range(i+1,9) for a in range(83))
 return {'flatness':flat(itertools.chain.from_iterable(S),83),'b':flat(labels(masks),83),'bc':flat(labels(both),83),'T_b':flat(pairs(masks),6806),'T_bc':flat(pairs(both),6806),'C6':F(cross,83*N)}
def serial(x):return None if x is None else [x.numerator,x.denominator]
with (gen/'rows.jsonl').open('w') as f:
 for uid in sorted(rows):
  r=rows[uid];S=inputs[uid];stats=rational(S,hits[uid]);lag=C.lag_count(S);assert lag['lag_counts']==r['lag_counts'] and lag['opportunities']==r['opportunities']
  for k,v in stats.items():assert abs(float(v)-r[k])<1e-8,(uid,k,float(v),r[k])
  c,o=lag['counts'],lag['bin_opportunities'];n=lag['S2'];e=F(c[0]+c[1],n) if n else None
  early=F(c[0],n) if n and all(o[:4]) else None;late=F(c[3],n) if n and all(o[:4]) else None
  ratio=F(c[0]*sum(o[1:4])*sum(c[1:3])*o[3],o[0]*sum(c[1:4])*c[3]*sum(o[1:3])) if n and all(o[:4]) and sum(c[1:4]) and sum(c[1:3]) and c[3] else None
  if ratio is None and n and all(o[:4]) and sum(c[1:4]) and sum(c[1:3]) and c[0] and not c[3]:ratio='inf'
  r['rational']={k:serial(v) for k,v in stats.items()};r['rational'].update(E8=serial(e),F_early=serial(early),F_late=serial(late),ratio=ratio if ratio=='inf' else serial(ratio))
  f.write(json.dumps(r,separators=(',',':'),allow_nan=True)+'\n')
print('prepared',len(rows))
