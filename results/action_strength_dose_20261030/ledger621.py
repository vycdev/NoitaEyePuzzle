"""Administrative intake only, after the research outputs have been sealed."""
import pathlib,json,hashlib,re,datetime
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parents[1]
assert (D/'RESEARCH_SEAL.json').exists()
pending=sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md'));fold=[];blocks=[]
for p in pending:
 b=p.read_bytes();text=b.decode('utf-8-sig');text=re.sub(r'\]\(\.\./\.\./','](../',text);text=re.sub(r'\]\(\.\./(?!results/|data/|scripts/|research-map)','](',text)
 fold.append(dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),administrative_only=True));blocks.append('### Administrative intake: '+p.name+'\n\n'+text.rstrip()+'\n')
summary='''On October 30, 2026, we prepared a fixed experiment with 31 action strengths and delays and completed all controls after one documented harness repair.
Both checks in the sixteen-group pilot worked, and the weakest immediate action produced about 301 more repeat returns per group than the strongest.
The required planning rate equals the final success threshold, so neither allowed sample size can reach eighty percent power; even perfect structural results give only about fifty-two to fifty-three percent.
We therefore stopped before selecting or confirming a mechanism, leaving the repeat crossings and best eligible strength unknown.
Physical replay, independent recounts and report rebuilds passed, incoming lane handoffs were filed administratively, and no readable unknown text or cipher solution appeared.'''
rows='''## Step621 action-strength dose — binding whole-rule power stop

|Date / Tier / ID|Hypothesis and test|Result and limits|
|---|---|---|
|2026-10-30 / Tier1 /621-theory|At fixed rail reader/delay, stronger nested matching tapes reduce post-fork returns; derive490/FIFO transport and504 conveyor implications.|PROVED conditional one-fork law: zero1..d, then w_d^T M^(lag-d-1)v; support≤4k. Formal stationary proxy enters band at32; natural prose crossings cannot be predicted numerically. [Report](ACTION_STRENGTH_DOSE_20261030.md).|
|2026-10-30 / Tier1 /621-controls|31 cells, two independent codecs/detectors, nested prefixes, full-strength611/K0 fixtures, mutations and every actual finalizer branch.|PASS after one empty n1 balancing-harness repair:1539 bank actions,1368 nesting comparisons,720 covariance ticks,136 physical packets,279 serialized finalizers. Zero doubles; zero-corner tie is not NULL_REACHES.|
|2026-10-30 / Tier1 /621-instruments|16 fresh groups/cell,8EN8FI; R2d0−R41d0 S2 and K0−own-null noncommutation exact paired sign flips.|PASS both p=.000030517578125; mean differences+300.9375 S2 and−371.875 NC. All31cells retained for instruments; no floor aggregation or pilot floor kills.|
|2026-10-30 / Tier1 /621-power|Exact full corner-count plus both McNemar tests at planted7/64 versus2/128 and1/128, optimistic certain floors; n256/512 require≥.80 power.|UNPOWERED: .529530264614/.520885315661, exact count-only ceilings .529530351178/.520885315661. Planning rate is at success boundary; no selection/confirmation, crossings/best-cell comparisons unestimated, weights unchanged.|
|2026-10-30 / Tier1 /621-validation|Independent physical replay and slow counters; empty rebuild from serialized rows.|PASS:1224 original/null packets byte replay,628524 original characters independently encoded/decoded,612null constraint checks,16slow whole-block recounts,279table rebuilds. Synthetic only; no readable unknown text, Eye input, SIGNAL, recovery or exclusion credit.|

NEXT: Plan power at a scientifically chosen arm rate strictly above7/64, retaining the current success threshold, then freeze a fresh action-strength dose study.

'''
p=ROOT/'notes/IDEAS.md';s=p.read_text();_,rest=s.split('\n\n',1)
if '## Step621 action-strength dose' not in rest:rest=rows+rest
if blocks:rest+='\n\n## Step621 delivery administrative handoffs\n\nThese rows are copied for lane1 ledger duty only after the research seal; their research content did not inform this run.\n\n'+'\n'.join(blocks)
p.write_text(summary+'\n\n'+rest)
for p in pending:p.unlink()
f=D/'LEDGER_FOLD.json';old=json.loads(f.read_text())['files'] if f.exists() else [];f.write_text(json.dumps(dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),administrative_only=True,files=old+fold,folded_count=len(old+fold)),indent=2,sort_keys=True)+'\n')
(ROOT/'README.md').write_text('''# Noita Eye Messages

**Unsolved; no readable Eye text or key recovered.** The [action-strength dose experiment, step621](notes/ACTION_STRENGTH_DOSE_20261030.md) authenticated and implemented31 paired synthetic cells, passed controls after one disclosed repair, and completed a16-group power pilot.

The pilot detects the dose contrast: two-pair immediate rail actions have **300.94 more S2 returns per group** than41-pair actions (exact paired p=.0000305). The experiment stops as **UNPOWERED** because its planning rate7/64 equals the CANDIDATE count threshold: even certain structural success gives only **52.95% /52.09% power** at256/512 groups, below80%.

No selection or confirmation cohort ran. S2 crossings for delays0/2/3 and best eligible strength remain unknown. All1224 packets replay,628524 original characters pass independent encoding/decoding,16blocks pass slow recounts, and279fixture tables rebuild exactly. No family weights or recovery-gate credit changed.

See the [ledger](notes/IDEAS.md), [research map](research-map.html), and unchanged [98% plus proven-equivalence recovery gate](AGENTS.md). Next: repair prospective power planning above the success boundary before freezing a fresh dose study.
''')
p=ROOT/'data/research-map.json';data=json.loads(p.read_text());node=next(x for x in data['nodes'] if x['id']=='fingerprint-catalogue');addition=' Step621 action-strength dose: authenticated611 closure;31cells;1539bank checks,720covariance ticks,1368nesting checks,279serialized finalizers PASS after one empty-n1 harness repair.16fresh groups/cell: R2d0-R41d0 meanS2+300.9375,K0-nullNC-371.875,both exactp=.000030517578125. Binding whole-rule power at planted7/64 equals count threshold: n256/512 optimistic powers.529530264614/.520885315661, count-only ceilings.529530351178/.520885315661; UNPOWERED, no selection/confirmation or crossing estimate.1224packets replay,628524characters independent physical codec,612null constraints,16slow blocks,279empty table rebuilds. Synthetic only; no weights, Eye fit, exclusion or recovery credit.'
if 'Step621 action-strength dose:' not in node['observed']:node['observed']+=addition
node['next']='Repair prospective power planning at an arm corner rate strictly above7/64, retain the current candidate threshold, then freeze a fresh action-strength dose study; no Eye fitting.'
path='notes/ACTION_STRENGTH_DOSE_20261030.md'
if not any(e['path']==path for e in node['evidence']):node['evidence'].append(dict(path=path,label='Step621 action-strength dose UNPOWERED: count-threshold planning ceiling; controls and pilot instruments pass'))
p.write_text(json.dumps(data,indent=2,ensure_ascii=True)+'\n')
print(json.dumps(dict(status='PASS',folded=len(fold),paths=[x['path'] for x in fold])))
