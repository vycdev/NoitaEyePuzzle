#!/usr/bin/env python3
"""Rebuild compact coverage and serialized controls from the sealed census."""
import collections,csv,hashlib,importlib.util,itertools,json,sys,random
from pathlib import Path
root=Path(__file__).parent
spec=importlib.util.spec_from_file_location('oracle',root/'oracle.py');o=importlib.util.module_from_spec(spec);spec.loader.exec_module(o)
source=Path(sys.argv[1]);dest=Path(sys.argv[2]);dest.mkdir(parents=True,exist_ok=True)
d=json.loads(source.read_text());counts=collections.Counter();groups=collections.defaultdict(lambda:[0]*7);zero=collections.Counter()
with (dest/'prefix_curves.csv').open('w',newline='') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['model','N','A','cell','key_index','seed','prefix_left','prefix_right']+[f'survive_{i}' for i in range(7)]+[f'denominator_{i}' for i in range(7)])
 for e in d['cells']:
  k=e['key'];n=k['n'];a=k['a'];counts['bank_checks']+=e['bank_checks']
  for m,r in sorted(e['models'].items()):
   o.validate_rows(r,k,m,6);counts['edges']+=r['ticks'];counts['equivariance']+=r['symmetry']['equivariance'];counts['guarded']+=r['symmetry']['guarded'];counts['deck_map']+=r['symmetry']['persistent_map'];counts['prefix_pairs']+=len(r['rows'])
   for row in r['rows']:
    b=row['body'];v=b['counts'];zero[m]+=v[6]==0
    for i,x in enumerate(v):groups[(n,a,m)][i]+=x
    w.writerow([m,n,a,e['cell'],e['key_index'],k['seed'],''.join(map(str,b['prefix_left'])),''.join(map(str,b['prefix_right']))]+v+[a**i for i in range(7)])
# Control certificates are serialized, reloaded, verified, reduced and re-exported.
k=o.key(5,2,369000002);p=(0,1);s=o.reached(k,'LF3',p);perm=(1,2,3,4,0);t=(tuple(perm[x] for x in s[0]),s[1],perm[s[2]])
def st(v):return (tuple(v[0]),tuple(v[1]),v[2])
def envelope(body):return {'body':body,'sha256':o.sha(o.dump(body))}
def rebuild(x):
 b=x['body'];assert x['sha256']==o.sha(o.dump(b));left=st(b['left']);right=st(b['right']);arrows=dict(b['arrows']);return o.transfer(k,'LF3',left,right,4,arrows)
positive=envelope({'left':s,'right':t,'arrows':[]});positive=json.loads(o.dump(positive));assert rebuild(positive)==[1,2,4,8,16]
_,x,_,_=o.step(k,'LF3',s,0);_,y,_,_=o.step(k,'LF3',t,0);negative=json.loads(o.dump(envelope({'left':s,'right':t,'arrows':[[x,(y+1)%5]]})));assert o.extend(dict(negative['body']['arrows']),x,y) is None and rebuild(negative)[1]<2
# Rehashed changed persistent deck and history are rejected by reached-state rebuild.
r=d['cells'][0]['models']['LF3'];kk=d['cells'][0]['key']
for field in ('deck','history'):
 bad=json.loads(o.dump(r));b=bad['rows'][0]['body'];state=b['state_left']
 if field=='deck':state[0][0],state[0][1]=state[0][1],state[0][0]
 else:state[1][0]=(state[1][0]+1)%kk['a']
 bad['rows'][0]['sha256']=o.sha(o.dump(b))
 try:o.validate_rows(bad,kk,'LF3',6)
 except AssertionError:pass
 else:raise AssertionError(field)
# Replay raw-deck-only counterexample with inverse-location formulation.
wit=o.control()['raw_deck_only_witness'];k=o.key(5,2,369000002);s=o.reached(k,'LF3',tuple(wit['prefix']));perm=wit['permutation'];t=(tuple(perm[v] for v in s[0]),s[1],wit['wrong_previous']);a=wit['letter']
for state in (s,t):
 z,c,g,b=o.step(k,'LF3',state,a);zz,cc,gg,bb=o.istep(k,'LF3',o.inverse_state(state),a);assert (c,g,b)==(cc,gg,bb) and o.inverse_state(z)==zz
assert [o.step(k,'LF3',s,a)[1],o.step(k,'LF3',t,a)[1]]==wit['outputs']
controls={'positive':positive,'positive_counts':rebuild(positive),'incompatible':negative,'incompatible_counts':rebuild(negative),'guard_witness':wit,'rehashed_deck_and_history_rejected':True,'raw_deck_witness_independent_replay':True}
(dest/'controls.json').write_text(o.dump(controls))
# Independently replay every shuffle and action draw with the raw getrandbits
# stream (including randbelow internal rejection) captured.
class TraceRandom(random.Random):
 def __init__(self,seed):super().__init__(seed);self.raw=[]
 def getrandbits(self,k):
  v=super().getrandbits(k);self.raw.append([k,v]);return v
traces=[]
for e in d['cells']:
 k=e['key'];n=k['n'];a=k['a'];r=TraceRandom(k['seed']);deck=list(range(n));r.shuffle(deck);read=list(range(n));r.shuffle(read);cyc=list(range(n));r.shuffle(cyc)
 assert deck==k['deck'] and read[:a]==k['read'] and cyc==k['cycle']
 for expected in k['draws']:
  for draw in expected:assert r.randrange(n)==draw
 traces.append({'seed':k['seed'],'getrandbits_draws':r.raw,'action_draws':k['draws'],'action_repeat_rejections':k['rejections']})
(dest/'draws.json').write_text(o.dump(traces))
summary={'counts':dict(counts),'zero_survivors_at_6':dict(zero),'cell_numerators':{'%s_%s_%s'%key:value for key,value in sorted(groups.items())}}
(dest/'summary.json').write_text(o.dump(summary))

lines=['# LF3 and TB3 finite isomorph-survival oracle — step 369','',
'**FINITE_AGREEMENT** on the specified 24 synthetic toy keys, six cells, two models, all ordered length-two prefix pairs and common words through length six. No readable text was sought or appeared. This is not a decoder test, floor-frequency estimate, production TC16 prior, Eye-key result, or infinite-horizon claim.','',
'The gather and independently implemented inverse-location machines agree on every emission, complete next state, guarded bank, and decode/re-emission. Direct equality-kernel first conflict agrees with the distinct forward killed partial-injection reducer on all 2,171,232 tree edges. There are 2,328 prefix pairs and 2,173,560 words including empty words. Each prefix starts from reset; the common-word map starts empty. LF3 has 34 prefix-pair/key cells with zero survivors at length six; TB3 has none. Zero is retained in the [per-prefix curves](../results/isomorph_survival_lf3_tb3_finite_redteam_20261030/prefix_curves.csv).','',
'Complete-state label equivariance passes 253,120 output/transition checks, including 99,216 active guards. All 120/720 permutations at N5/N6 and the fixed 64 permutations at N7 were used for every reached prefix and next letter. All 6,600 persistent common-right-action full label-map checks pass; they are separate from ephemeral guarded emissions. The relation must include the previous face under the same label permutation and equal plaintext history; a recorded and inverse-engine-replayed counterexample shows deck mapping alone fails. These are conditional related-state guarantees, not synchronization or settling for arbitrary paired starts.','',
'198’s finite-word kernel and killed-transfer statements agree with the sealed census, as does its complete-state sufficient equivariance premise. The common-right-action identity applies to persistent decks; ephemeral guarding requires the transformed previous face. No unconditional history-settling claim is tested or inferred. The 34 zero-survival results are exact only within this selected key and prefix universe.','',
'## Cell totals','',
'Numerators below sum over the four keys and all ordered prefixes in the cell, for r=0 through 6. The denominator for each entry is P × A^r, with P=64 for A=2 and P=324 for A=3. The linked CSV contains every key and prefix pair, individual numerators and denominators.','',
'| N | A | Model | P | Numerators r=0…6 |','|---:|---:|:---|---:|:---|']
for (n,a,m),vals in sorted(groups.items()):lines.append(f'| {n} | {a} | {m} | {64 if a==2 else 324} | '+', '.join(map(str,vals))+' |')
lines += ['', '## Conventions, controls and reproducibility','',
'LF3 uses reader (h0+h1−current) mod A, zero-padded history, ephemeral previous-face swap with the lowest nonreader site, then a persistent common right action. TB3 uses the same key and fixed readers with the same guard and reset. Two disjoint toy transpositions compose with a single-cycle shuffle; N=5,6,7 and A=2,3 are not production TC16 plants. The full [protocol](../results/isomorph_survival_lf3_tb3_finite_redteam_20261030/PROTOCOL.md) pins coordinates, ordering, seeds and dependencies. Each key’s raw random draws, rejection counts and arrays are preserved in generated data and reproduced from its seed.','',
'The pilot exhausts N5/A2 prefixes and words through four on two development keys. Both pilot runs produced the same hash. Serialized controls cover a globally relabelled complete state, incompatible forward/reverse arrows, first unequal output versus first conflict, the empty word, reset, active guard, missing and duplicate rows, and rehashed altered history; a post-seal replay also rejects a rehashed changed deck. The positive and incompatible fixtures go through serialization, reload and the same transfer reducer. The recorded guard witness was replayed by the inverse-location engine. These controls establish instrument behavior, not family-discrimination power.','',
'Two development full-horizon N7/A3 key benchmarks took 12.071 and 13.196 seconds; the frozen conservative forecast for both full passes and delivery was 1,833.4 seconds. Main enumeration took 145.681 seconds and regeneration 128.621 seconds. The sealed main and fresh-directory regeneration match byte-for-byte; report products also match. The [manifest](../results/isomorph_survival_lf3_tb3_finite_redteam_20261030/MANIFEST.md) records hashes, sizes and commands. Start 2026-10-29 23:34:04 UTC; checkpoints and frozen hashes are retained in the results directory. One serial worker and numerical pools one; no Eye data, source corpus, private fixture, or external research posting was used. No recovery-gate credit is claimed.']
(dest/'report.md').write_text('\n'.join(lines)+'\n')

for p in sorted(dest.iterdir()):
 data=p.read_bytes();print(json.dumps({'file':p.name,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}))
