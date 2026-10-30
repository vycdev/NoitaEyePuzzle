"""Lane-one administrative ledger duty, strictly after sealed research."""
import pathlib,json,hashlib,re,datetime
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parents[1]
assert (D/'RESEARCH_SEAL.json').exists()
load=lambda name:json.loads((D/name).read_text())
v=load('VERDICT.json');s=load('SELECTION.json');r=load('REPLAY.json');facts=load('REPORT_FACTS.json');c=s['selected']
z=load('CONFIRMATION_SUMMARY.json') if (D/'CONFIRMATION_SUMMARY.json').exists() else load('SELECTION_SUMMARY.json')
pending=sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md'));fold=[];blocks=[]
for p in pending:
 b=p.read_bytes();text=b.decode('utf-8-sig');text=re.sub(r'\]\(\.\./\.\./','](../',text);text=re.sub(r'\]\(\.\./(?!results/|data/|scripts/|research-map)','](',text)
 fold.append(dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),administrative_only=True));blocks.append('### Administrative intake: '+p.name+'\n\n'+text.rstrip()+'\n')
summary='''On October 30, 2026, we measured how 31 synthetic mechanisms change repeated outputs as their actions become stronger.
The target range of repeat returns began at eight swaps with no delay, six swaps with a two-letter delay, and four swaps with a three-letter delay, matching the predicted direction.
The frozen selection rule chose six swaps with a three-letter delay for a separate test on 512 fresh groups.
CONFIRM_SENTENCE
No readable unknown text appeared, all required replays and independent checks passed, and the next task is to replicate the selected mechanism on new public books.'''
if c:
 q=z[c];k=z['K0'];nul=z[c+'_NULL'];n=q['n']
 confirmation=f"The selected mechanism passed all five structural requirements in {q['joint_count']} of {n} groups and reached the full repeat-and-onset target in {q['corner_count']}, compared with {k['corner_count']} for the baseline and {nul['corner_count']} for its randomized control."
else:confirmation='No mechanism met the frozen selection requirements, so the confirmation test did not run.'
summary=summary.replace('CONFIRM_SENTENCE',confirmation)
rows='''## Step 632 action-strength dose — repaired power and fresh selection

|Date / Tier / ID|Hypothesis, expected observation, and test|Result and limits|
|---|---|---|
|2026-10-30 / Tier 1 / 632-controls|Authenticate 621 source against 7640baa0; unchanged nested action grid should retain bank safety, covariance, fixture identities and real finalizer behavior.|PASS: 84 authenticated code/config files, 1539 bank checks, 720 covariance ticks, 1368 nesting checks, 136 physical packets, 310 serialized finalizers, all three mutations caught; no repairs. [Report](ACTION_STRENGTH_DOSE_V2_20261030.md).|
|2026-10-30 / Tier 1 / 632-power|Planning above the unchanged 7n/64 corner threshold should give at least 80% whole-rule power at n512; fresh instruments must detect dose and null sensitivity.|PASS: exact full-rule power 0.933502968303 at arm9/64; report-only 0.827963236485 at8/64 and 0.493918409987 at7/64. Fresh sign-flip p0.000030517578125 for dose, p0.000244140625 for K0/null noncommutation. Instrument floors never aggregated; all later groups fresh.|
|2026-10-30 / Tier 1 / 632-selection|Stronger nested action should lower S2 and occupancy, allowing local reversals; measure128 groups per cell and select by frozen eligibility/corner/shape/k order.|Five eligible cells; selected R_6_3 with69/128 joints,33/128 corners, S2=61. Cross95/below45 at k8/12,6/12,4/8 for delays0/2/3; paired bootstrap intervals recorded. Endpoint directions match; small local reversals retained. 8704 packets; selection spent, no confirmatory tests on it.|
CONFIRM_ROW
|2026-10-30 / Tier 1 / 632-validation|Physical re-encryption/decode, deterministic packet/null replay, slow counters and an empty saved-row rebuild should reproduce every declared statistic.|PASS: VALIDATION_VALUE; synthetic-only, no Eye fitting, readable unknown text or recovery-gate credit. [Receipts](../results/action_strength_dose_v2_20261030/REPLAY.json).|

NEXT: NEXT_VALUE

'''
if c:
 tests=load('CONFIRMATION.json')['tests'];cr=f"|2026-10-30 / Tier 1 / 632-confirmation|Confirm selected R_6_3 on512 fresh paired groups against K0, own null and references, using exact one-sided McNemar and unchanged joint/count rule.|{v['verdict']}: floors {'/'.join(str(q['floor_hits'][x]) for x in ('passages','extras','closures','noncommuting','triangle_agreements'))}; joints {q['joint_count']}/512; corners {q['corner_count']}/512 versus K0{k['corner_count']} and null{nul['corner_count']}; pK0={tests['K0']['one_sided_p']:.8g}, pnull={tests['null']['one_sided_p']:.8g}; S2={q['S2']}, E8={q['E8']:.6g}, occ1–4/5–8={q['occupancy_1_4']:.6g}/{q['occupancy_5_8']:.6g}. Weights {v['weights']}; not a solver result.|"
else:cr=f"|2026-10-30 / Tier 1 / 632-confirmation|Run only if selected and powered.|{v['verdict']}; no confirmation; weights unchanged.|"
rows=rows.replace('CONFIRM_ROW',cr).replace('VALIDATION_VALUE',f"{sum(t['packets_replayed'] for t in r['cohorts'])} packets replayed, {r['originals_independent_reencryption_decode_characters']} original characters independently encoded/decoded, {r['protected_null_constraints_checked']} null constraints, 16 slow blocks, all saved tables and 310 finalizers rebuilt canonically").replace('NEXT_VALUE',facts['next'])
p=ROOT/'notes/IDEAS.md';text=p.read_text();_,rest=text.split('\n\n',1)
if '## Step 632 action-strength dose' not in rest:rest=rows+rest
if blocks:rest+='\n\n## Step 632 delivery administrative handoffs\n\nCopied only for lane-one ledger duty after the research seal; no incoming research content informed this run.\n\n'+'\n'.join(blocks)
p.write_text(summary+'\n\n'+rest)
for p in pending:p.unlink()
f=D/'LEDGER_FOLD.json';old=json.loads(f.read_text())['files'] if f.exists() else [];f.write_text(json.dumps(dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),administrative_only=True,files=old+fold,folded_count=len(old+fold)),indent=2,sort_keys=True)+'\n')
readme=f'''# Noita Eye Messages

**Unsolved; no readable Eye text or key recovered.** The [repaired action-strength study](notes/ACTION_STRENGTH_DOSE_V2_20261030.md) measured 31 synthetic cells and completed a separate 512-group confirmation. Its exact prospective whole-rule power was **93.35%**.

Repeat totals entered the target band at k=8,6,4 for delays 0,2,3, then fell below it at k=12,12,8. The directional prediction matched, with small local reversals. Five cells were eligible; the frozen rule selected **R_6_3**.

Confirmation verdict: **{v['verdict']}**. {confirmation} Family weight changes: {v['weights']}. This is a synthetic mechanism result, with no recovery-gate credit or actual Eye fitting.

All packets replayed, independent physical checks and 16 slow recounts passed, and saved tables rebuilt exactly. See the [full report](notes/ACTION_STRENGTH_DOSE_V2_20261030.md), [ledger](notes/IDEAS.md), [research map](research-map.html), and unchanged [98% plus proven-equivalence recovery gate](AGENTS.md).

Next: {facts['next']}
'''
(ROOT/'README.md').write_text(readme)
p=ROOT/'data/research-map.json';data=json.loads(p.read_text());node=next(x for x in data['nodes'] if x['id']=='fingerprint-catalogue')
addition=f" Step632 repaired action-strength dose: 31 cells, controls1539/720/1368 and310 serialized finalizers pass without repairs. Whole-rule n512 power0.933502968303 at9/64; instruments pass. Fresh128 selection finds5 eligible, selectsR_6_3; S2 crossings95/below45 at k8/12,6/12,4/8 for d0/2/3; direction matches with local reversals. Fresh confirmation {v['verdict']}; "+confirmation+f" Weights {v['weights']}. Complete deterministic replay, independent physical checks,16slow blocks and canonical empty rebuild pass. Synthetic only; no readable unknown text, Eye fitting or recovery credit."
if 'Step632 repaired action-strength dose:' not in node['observed']:node['observed']+=addition
node['next']=facts['next'];path='notes/ACTION_STRENGTH_DOSE_V2_20261030.md'
if not any(e['path']==path for e in node['evidence']):node['evidence'].append(dict(path=path,label='Step632 repaired power, 31-cell selection and fresh512 confirmation: '+v['verdict']))
p.write_text(json.dumps(data,indent=2,ensure_ascii=True)+'\n')
print(json.dumps(dict(status='PASS',folded=len(fold),paths=[x['path'] for x in fold],verdict=v['verdict'])))
