"""Delivery-only administrative intake; never consumes handoffs as research evidence."""
import pathlib,json,hashlib,re,datetime
ROOT=pathlib.Path(__file__).resolve().parents[2];D=pathlib.Path(__file__).resolve().parent
assert (D/'RESEARCH_SEAL.json').exists()
pending=sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md'));fold=[];blocks=[]
for p in pending:
 b=p.read_bytes();text=b.decode('utf-8-sig')
 # Rebase note-level links one directory up after moving prose from pending to notes.
 text=re.sub(r'\]\(\.\./\.\./','](../',text)
 text=re.sub(r'\]\(\.\./(?!results/|data/|scripts/|research-map)','](',text)
 blocks.append('### Administrative intake: '+p.name+'\n\n'+text.rstrip()+'\n')
 fold.append(dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),administrative_only=True))
ledger=ROOT/'notes/IDEAS.md';s=ledger.read_text();first,rest=s.split('\n\n',1)
summary='''On October 30, 2026, we repaired the table ordering and completed the frozen synthetic Marathon32 experiment with 128 fresh groups per retained mechanism.
The strongest structural mechanism passed all five structural checks in 109 of 128 groups, but none reached the required combined pattern because repeats were too scarce.
Switching off the comparison mechanism's guard reduced successful triangle checks from 31 to 23, so the guard was not the main cause of its deficit in this experiment.
All physical replays and independent recounts passed, and no readable unknown text, cipher solution, or family-weight change appeared.
We filed incoming lane reports with their original qualifications, and the next task is to separate action strength from reader and delay effects using fresh synthetic groups.'''
rows='''## Step611 Marathon32 rerun — frozen arms and direct guard contrast

|Date / Tier / ID|Hypothesis and test|Result and limits|
|---|---|---|
|2026-10-30 / Tier1 / 611-controls|Deterministic arm-list tables survive sorted JSON, and unchanged detectors can measure paired QT guard on/off with doubles.|PASS: 108 serialized main fixtures and 5 guard fixtures; 85,932 structural toy words, zero doubles; 26 doubles accepted in full-size NG control. One formatting repair, zero logic/numerical repairs. [Report](MARATHON32_RERUN_20261030.md).|
|2026-10-30 / Tier1 / 611-SND_0|Frozen maximal 41-pair action, fixed rail reader and d0 can retain five floors while reaching the repeat corner; fresh paired pilot/main and own block null.|NULL_REACHES: five-floor hits113/116/112/116/115, joints109/128, corner0/128 exact95%[0,2.8408%]; S2=20, E8=.208711, occ1–4/5–8/9–16=.006944/.013889/.017361. Own null corners0/128, joints114/128. No weights or cipher SIGNAL. [Report](MARATHON32_RERUN_20261030.md).|
|2026-10-30 / Tier1 / 611-BRIDGE_2|Frozen admissible bridge port plus d2 reader/actions, measured without retuning.|NULL_REACHES: joints88/128, corners0/128, S2=21; own null corners0/128. Changes reader/action/delay together, so no guard-only attribution. [Report](MARATHON32_RERUN_20261030.md).|
|2026-10-30 / Tier1 / 611-LIFT_2|Frozen lifted matching plus d2 reader/actions, measured without retuning.|NULL_REACHES: joints78/128, corners0/128, S2=19.5; own null corners0/128. No family exclusion or recovery credit. [Report](MARATHON32_RERUN_20261030.md).|
|2026-10-30 / Tier1 / 611-WEAVE_2|Frozen common matching with edge switches in the unchanged 16-group power/selection pilot.|PILOT_ONLY: joints13/16, corners0/16; fourth frozen distance .678743, unselected, not killed. No main estimate or negative family coverage. [Report](MARATHON32_RERUN_20261030.md).|
|2026-10-30 / Tier1 / 611-guard|Paired identical QT_TC6_3 key/source with guard alone off measures whether guard explains half the K0 triangle-hit deficit.|GUARD_NOT_MAIN_CAUSE: GAP22/128; EFFECT−8/128, paired95%[−14/128,−2/128]. Joints also−8/128. NG3141doubles, mean24.5391/group,128/128groups; report-only, no null/kill/selection/weight. [Report](MARATHON32_RERUN_20261030.md).|

'''
# Keep a single run block if this administrative helper is rerun after rebase.
if '## Step611 Marathon32 rerun' not in rest:rest=rows+rest
if blocks:rest+='\n\n## Step611 delivery administrative handoffs\n\nThese incoming rows were folded only after this run was sealed; their research content did not inform its settings or conclusions.\n\n'+'\n'.join(blocks)
ledger.write_text(summary+'\n\n'+rest)
for p in pending:p.unlink()
receipt_path=D/'LEDGER_FOLD.json'
previous=json.loads(receipt_path.read_text())['files'] if receipt_path.exists() else []
receipt_path.write_text(json.dumps(dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),administrative_only=True,files=previous+fold,folded_count=len(previous+fold)),indent=2,sort_keys=True)+'\n')
(ROOT/'README.md').write_text('''# Noita Eye Messages

**Unsolved; no readable Eye text or key recovered.** The [Marathon32 rerun, step611](notes/MARATHON32_RERUN_20261030.md) repaired table ordering and completed 128 fresh synthetic groups per retained arm: SND_0, BRIDGE_2 and LIFT_2.

Best SND_0 passed the five structural floors in **109/128** groups, versus K0's **51/128**, but had **0/128 corners** and median S2 **20**, below the required 45–95 range. Its own null also had zero corners, giving **NULL_REACHES** and no weight change.

The paired guard-only contrast gives **GUARD_NOT_MAIN_CAUSE**: switching QT's guard off reduced triangle-floor hits from **31 to23/128**, effect **−6.25 percentage points**, paired95% **[−10.94,−1.56]**. Guard-off outputs average24.54doubles per group. All physical replays, independent recounts and table rebuilds passed.

Lane1's [ledger](notes/IDEAS.md) preserves incoming handoffs and their original limits. See the [research map](research-map.html) and unchanged [98% plus proven-equivalence recovery gate](AGENTS.md).

Next: Separate action-strength effects from reader and delay at fixed settings on fresh synthetic groups.
''')
# Append only this sealed run to the existing node; no incoming report is opened or used.
p=ROOT/'data/research-map.json';data=json.loads(p.read_text());n=next(x for x in data['nodes'] if x['id']=='fingerprint-catalogue')
addition=' Step611 authorized Marathon32 rerun: deterministic table order, all controls pass, pilot paired p=.00006103515625 both, runtime-only main128. KeptBRIDGE2/SND0/LIFT2; bestSND0 floors113/116/112/116/115,joints109/128,corners0/128,ownnull0/128,S2=20,E8=.208711; NULL_REACHES,weightsnone. Paired QT guard-off triangle hits23vs31/128,GAP22/128,EFFECT-8/128,95%[-14/128,-2/128],GUARD_NOT_MAIN_CAUSE;3141doubles,reportonly. All1919packets replay,1059864characters independently physically reencr/decode;26slow whole-block recounts/1325passages and empty report rebuild pass. Synthetic only,no Eye or recovery credit.'
if 'Step611 authorized Marathon32 rerun' not in n['observed']:n['observed']+=addition
n['next']='Separate structural action strength from reader and commit delay at fixed settings on fresh synthetic groups; no Eye fitting. Preserve the zero-corner NULL_REACHES result and direct guard-only contrast.'
path='notes/MARATHON32_RERUN_20261030.md'
if not any(e['path']==path for e in n['evidence']):n['evidence'].append(dict(path=path,label='Step611 frozen128-group rerun NULL_REACHES; paired guard-only GUARD_NOT_MAIN_CAUSE'))
p.write_text(json.dumps(data,indent=2,ensure_ascii=True)+'\n')
print(json.dumps(dict(status='PASS',folded=len(fold),files=[r['path'] for r in fold])))
