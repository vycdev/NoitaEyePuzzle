from a30_speed942_common import *
def profile():
 rows=[]
 for rule in RULES:
  root=oldroot(rule);sh=[s for s in read(root/'SHARDS.json')if s['rule']==rule];hist=collections.Counter()
  for s in sh:hist.update({int(k):v for k,v in s['result']['depths'].items()})
  n=sum(hist.values());work=sum((d+1)*v for d,v in hist.items());bounds=[0]+list(itertools.accumulate(L[b]for b in [4,0,1,2,3,5,6,7,8]));perbody=[sum(v for d,v in hist.items()if bounds[i]<=d<bounds[i+1])for i in range(9)]
  timing=[r for r in read(root/'TIMING_INPUTS.json')['rows']if r['rule']==rule]
  rows.append(dict(rule=rule,words=n,depth_histogram=dict(sorted(hist.items())),mean_successful_emissions=sum(d*v for d,v in hist.items())/n,body_rejections=perbody,decode_work_past_depth={str(d):sum(max(0,k+1-d)*v for k,v in hist.items())/work for d in [4,5,6,8,12,20,40,136]},survival_fraction={str(d):sum(v for k,v in hist.items()if k>=d)/n for d in [4,5,6,8,12,20,40,136]},warmup_label_seconds=[r['warmup']['seconds']for r in timing],old_shard_seconds=sum(s['result']['seconds']for s in sh)))
 write(R/'PROFILE.json',dict(rows=rows,basis='Pinned936/939 final SHARDS and TIMING_INPUTS; depth counts include successful emissions before rejecting probe. No new timing yet.'))
 lines=['# Frozen profile before new-engine record timings','', 'The existing code builds action tables at initialization, filters 4,900,320 affine/route labels, counts stable keyword completions with a memo, and enumerates full keywords with recursive callbacks. Each candidate clears face histories, repeats the first four keyword-independent emissions and reconstructs the encountered face path. This is the dominant per-word cost. Setup and label enumeration are packet costs; keyword enumeration and decoding are intertwined in the old leaf callback. Stage1 measurements separate enumeration-only from the combined loop; these are diagnostic wall times, not subtractive CPU attribution.','', '|Rule|Words|Mean decoded|Reject in first body|Historical label seconds|Old shard seconds|','|---|---:|---:|---:|---|---:|']
 for x in rows:lines.append(f"|{x['rule']}|{x['words']}|{x['mean_successful_emissions']:.3f}|{x['body_rejections'][0]}|{min(x['warmup_label_seconds']):.3f}–{max(x['warmup_label_seconds']):.3f}|{x['old_shard_seconds']:.3f}|")
 lines+=['','PROFILE.json gives every rejection depth, survival fraction and fraction of emitted/probed work after each depth. Body rejections are in order 4,0,1,2,3,5,6,7,8. Setup is bounded by the separately charged builds/initializations; no claim of an exact sampling-profiler decomposition is made.']
 (R/'PROFILE.md').write_text('\n'.join(lines)+'\n')
 (R/'SPEED_PLAN.md').write_text('''# Frozen speed plan — before any new engine timing

Prototype each of the four following candidates on the first B3 PLANT shard
and its middle (j=3) shard from939, precisely the same half-open rank ranges.
Run the old final939 engine on those ranges in the same process session.
Two short shards per candidate; no acceptance or scientific settings change.
Selection: at least1.5x aggregate paired words/second over baseline. If none,
stop NO_SPEEDUP. A passing candidate is tested on all six rules and16original
shards/rule; retain old packages for any failed control or<1.5x final speed.

1. LAZY: prune stable-order keyword DFS nodes with a partial decoder. Expected
5–100x when a first illegal reader depends on only1–3keyword symbols. A partial
emission is evaluated only if every action needed on that face path is known;
otherwise stop that body as UNKNOWN. A proved illegal reader rejects every
completion of that node. Exact DP subtree counts intersect the requested rank
interval, so skipped words remain fully accounted and tied words remain present.

2. LAZY_ALL: same but continue to other bodies when a body needs an unbound
symbol. Expected additional1–3x on opening differences. Legality is the
conjunction of nine reset bodies; UNKNOWN never rejects. Complete accepted
leaves are independently fully decoded in the unchanged physical model.

3. MEMO: ordinary complete-word DFS plus per-label failed-dependency cache.
Expected2–20x. Record exactly which word entries a failed chronological decode
consulted; cache failures by their values. Replay is valid only at the same
route/affine label and packet. Unconsulted entries cannot affect that failure.
No accepted result is cached or omitted; every accepted nominal key is emitted.
This is memoization, not an unproved alias-group quotient.

4. FAST_LEAF: precompute ciphertext predecessor times and initial shifts; skip
the first four keyword-independent emissions and use direct action indexing.
Expected1.2–2x. Predecessor times depend only on ciphertext, and the first four
emissions have no keyword dependence. Every later physical action and bank
check stays identical. This changes evaluation cost only, never accepted keys.

Also considered: an alias-orbit quotient (not used without a proved group
acting on stable-route and affine labels), bitsliced batches (divergent depths
and indirect face paths make a win uncertain), CDCL/CP with blocking clauses
(completeness possible, but encoding 1027 state paths dominates setup). They
are alternatives, not claims of implemented or timed prototypes.

All prototypes and verification are serial; count every build, setup, control,
replay and timing in MACHINE.jsonl. Only new random seeds942000000..942999999.
No new gate cohort or Eye input is generated/read/hashed.
''')
 clock('stage1_plan_frozen',profile_sha256=sha(R/'PROFILE.json'),speed_plan_sha256=sha(R/'SPEED_PLAN.md'))
if __name__=='__main__':stage('stage1_profile_plan',profile)
