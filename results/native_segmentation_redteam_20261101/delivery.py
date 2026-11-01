"""Owned receipt and lane1 documentary ledger delivery; no scientific reruns."""
import datetime,hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
REPO=ROOT.parent.parent
def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def write(name,x): (ROOT/name).write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()

def receipts():
    seal=json.loads((ROOT/'SEAL.json').read_text())
    freeze=json.loads((ROOT/'FREEZE.json').read_text())
    for f in ('observer.py','validate.py'):
        assert digest(ROOT/f)==seal['pins'][f]==freeze['code_pins'][f]
    for f in ('work.py','PROOF.md'): assert digest(ROOT/f)==freeze['code_pins'][f]
    write('ACCESS.json',dict(utc=now(),initial_allowlist=['AGENTS.md','notes/IDEAS.md','data/research-map.json','README.md','.gitignore','notes/pending filename inventory'],
      events=[dict(stage='start',utc='2026-11-01T07:27:03Z'),
              dict(stage='independent_observer_seal',utc=seal['utc'],implementation_reads=0,detailed803_reads=0),
              dict(stage='803_note_and_six_required_evidence_files',after=seal['utc'],before='2026-11-01T07:30:56Z',implementation=False),
              dict(stage='final_prepilot_freeze',utc=freeze['final_pre_pilot_utc']),
              dict(stage='independent_comparison_outputs_sealed',utc=json.loads((ROOT/'INDEPENDENT_SEAL.json').read_text())['utc']),
              dict(stage='empty_storage_rebuild_complete',utc=json.loads((ROOT/'REBUILD.json').read_text())['utc']),
              dict(stage='first_historical_implementation_read',after='2026-11-01T07:33:13.020291Z',by='2026-11-01T07:33:31Z',paths=['observer803.py','engine803.py','verify803.py']),
              dict(stage='historical_comparison_complete',utc=json.loads((ROOT/'COMPARISON.json').read_text())['utc'])],
      output_blinded=False,early_implementation_reads=0,control_order_missed=False,
      prospective_adapter_review='Complete first controls passed; decision-render/bounded69 integration strengthened and all controls rerun before pilot. No required late control.',
      runtime_amendments=['Owned-child SIGTERM rehearsal added after first launcher seal, before first use.','Comparison dispatch added after independent output seal/rebuild; scientific observer/validator/work/proof unchanged.'],
      optional_annotation='Sufficiency argument drafted in prospective proof; certified as a result only in post-replication report. No minimality claim.',
      final_code_pins={f:digest(ROOT/f) for f in ('observer.py','validate.py','work.py','run.py','comparison.py','PROOF.md')}))
    rows=json.loads((ROOT/'RUNTIME.json').read_text()); delta=sum(r['inclusive_cpu_seconds'] for r in rows)
    charge=sum(2*r['wall_seconds']+2 for r in rows)+20
    assert all(r['returncode']==0 and r['collected'] for r in rows) and charge<600
    write('RUNTIME_SUMMARY.json',dict(utc=now(),handles_created=len(rows),handles_collected=len(rows),uncollected=0,
       worker_spawned_descendants=0,scientific_workers_concurrent=1,maximum_supervisor_plus_worker=2,
       interruption_proved=rows[0]['forwarded']==[15],startup_stalls=sum(r['startup_stall'] for r in rows),relaunches=0,
       watched_inclusive_cpu_delta_seconds=delta,delta_excludes_controller_import_bootstrap=True,
       conservative_cpu_charge_seconds=charge,charge_formula='sum(2*watched_wall_seconds+2 per launch)+20 auxiliary bootstrap/metadata allowance',
       cpu_units='resource macOS ru_utime and ru_stime are seconds, self plus all waited children; no division',cap_seconds=600,
       wall_deadline='2026-11-01T10:27:03Z',delivery_reserve_seconds=1800,scientific_finish='2026-11-01T07:34:38.034821Z'))
    files=[]
    for name in ('tiny.jsonl','native.json','native0.txt','native1.txt'):
        for folder in (ROOT/'generated',ROOT/'generated/rebuild'):
            p=folder/name; files.append(dict(path=str(p.relative_to(REPO)),bytes=p.stat().st_size,sha256=digest(p)))
    write('GENERATED_MANIFEST.json',dict(utc=now(),files=files,regenerate='See REPRODUCE.md: stages lifecycle controls pilot main rebuild comparison in fresh owned storage',dependencies='Python3.12 standard library only',seed='none; exhaustive domain and explicit deterministic native recipe'))

def fold():
    ledger=REPO/'notes/IDEAS.md'; text=ledger.read_text(); rows=[]
    pending=REPO/'notes/pending'
    for p in sorted(pending.glob('*_IDEAS_ROWS.md')):
        raw=p.read_bytes(); sha=hashlib.sha256(raw).hexdigest()
        marker=f'<!-- step805 documentary fold: {p.name} sha256:{sha} -->'
        if marker not in text:
            text+='\n\n'+marker+'\n\n'+raw.decode().rstrip()+'\n'
        rows.append(dict(path=str(p.relative_to(REPO)),bytes=len(raw),sha256=sha,documentary_only=True))
        ledger.write_text(text); p.unlink()
    write('LEDGER_FOLD.json',dict(utc=now(),folded=rows,scientific_handoff_replays=0,qualifications_preserved=True,no_dependency_on806_807=True))

def shared():
    ledger=REPO/'notes/IDEAS.md'; text=ledger.read_text(); marker='<!-- native-segmentation-redteam step805 -->'
    summary=('On November 1, no readable Eye text appeared, and the puzzle remains unsolved.\n'
      'An independent program confirmed that two made-up message pairs can share the same full position graph while their matching blocks split differently.\n'
      'All 8,836 small cases and both full-size examples passed a separate rebuild and comparison with the older program.\n'
      'The result describes missing block-boundary information and gives no evidence for a cipher family or a recovered message.\n'
      'The next proposed task is to prove whether a compact record of conflicts can recover those block boundaries.\n\n')
    if marker not in text:
        text=text.split('\n\n',1)[1]
        entry='''<!-- native-segmentation-redteam step805 -->
## Step805 — independent native fixed-G segmentation witness

|Date / Tier / ID|Hypothesis and test|Result and scope|
|---|---|---|
|2026-11-01 / Tier1 /805-seal|Independently implement exhaustive intervals, named graph, exact two-body counter and separate report validator before803 detailed evidence/code.|REPLICATION_COMPLETE; observer sealed07:29:14Z, independent outputs sealed07:33:03Z, rebuild07:33:13Z, first historical code by07:33:31Z. Published outcomes known; no outcome blinding claimed. [Report](NATIVE_SEGMENTATION_REDTEAM_20261101.md).|
|2026-11-01 / Tier1 /805-controls|Actual strings/counter/JSON/decision/renderer/parser/separate counts before pilot; scalar/name, conflict, boundary, cut, overlap and missing/cap faults.|17 fixture rows plus actual algebraic69 and bound variants;12 mutants detected. Integrated report/bounded69 adapters reviewed and complete controls rerun before pilot;0required late controls. Owned SIGTERM forwarded/collected. Pilot256 tiny pairs+2length88 surrogates passes; factor2 forecast98.489229CPU seconds.|
|2026-11-01 / Tier1 /805-finite|Exhaust every ordered no-double alphabet3 pair, lengths0..5, tiny3/1/1/4; replay sole declared native switch from recipe.|94strings,8836pairs;3360nonempty,4536raw windows,24raw closures. Native length88 raw3→4, closures0→1; exact fullG/cuts equal,3unions/144edges/32size2+28size4components. Repeat-anchor proof quantifies all class namings/offsets/intervals, explicitly excludes+1forward/−1inverse. No missing isolation lemma.|
|2026-11-01 / Tier1 /805-rebuild|Complete independent relation-set/intersection/edge-saturation rebuild, then compare sealed outputs to both803 scanners and counters.|8836tiny+2native pairs byte-identical in empty storage;0historical differences;288H pairs checked,28existing manifest pins match. Watched CPU deltas21.009749s; conservative bootstrap-inclusive charge76.275673s<600.7/7own handles collected,0stalls/relaunches. Current cadence earned;792/790 and799/802 qualifications unchanged. No Eye input/text, changed Boolean card, family information/null support, key bits or recovery credit.|
|2026-11-01 / Tier1 /805-U1|Prove whether conflict-position pairs plus source-repeat and literal masks determine windows without full symbol names.|UNBUILT rank1;20min; no minimality or new study claimed.|
|2026-11-01 / Tier1 /805-U2|Prove sharp native witness length bound under at-most-two-occurrences anchors.|UNBUILT rank2;40min.|
|2026-11-01 / Tier1 /805-U3|Characterize equality-partition restrictions making G sufficient for raw segmentation.|UNBUILT rank3;30min.|
|2026-11-01 / Tier1 /805-U4|Produce a checkable repeat-start/forced-conflict isolation certificate.|UNBUILT rank4;20min.|
|2026-11-01 / Tier1 /805-U5|Derive general two-body segmentation-walk versus positional-cycle-rank identities.|UNBUILT rank5;20min.|

'''
        ledger.write_text(summary+entry+text)
    readme='''# Noita Eye Messages

**Unsolved; no readable Eye text or key recovered.** [Step805](notes/NATIVE_SEGMENTATION_REDTEAM_20261101.md) independently confirms the native fixed-graph segmentation witness: two synthetic length88 pairs have the same entire named position graph, while raw windows change3→4 and exact raw closure walks0→1.

**REPLICATION_COMPLETE.** All8,836 tiny pairs and both native pairs pass a separate empty-storage rebuild and historical comparison with zero disagreements. The independent observer and output seals preceded historical implementation access. This completes the current independent cadence;799/802 retain their ordering failures. The result gives no changed Boolean card, family information, positive-support null, key bits or recovery credit.

See the [ledger](notes/IDEAS.md), [research map](research-map.html) and unchanged [98% plus proven-equivalence gate](AGENTS.md).

Next: Prove whether conflict-position pairs plus source-repeat and literal masks reconstruct native maximal windows without full symbol names.
'''
    (REPO/'README.md').write_text(readme)
    p=REPO/'data/research-map.json'; data=json.loads(p.read_text())
    node=next(n for n in data['nodes'] if n['id']=='idea-marathon-five-passage-groupoid')
    if 'Step805:' not in node['observed']:
        node['observed']+=' Step805: independent native fixed-G segmentation REPLICATION_COMPLETE. Pre803-code observer/output seals; all8836 no-double alphabet3 pairs, lengths0..5, and both native length88 pairs pass a separate empty-storage rebuild and historical comparison,0disagreements. Native raw3to4/exact closures0to1 with entire named G/cuts identical:3unions,144edges,32size2+28size4components. Isolation proof handles+1forward/−1inverse conflicts;28existing803 manifest pins match.'
        node['limits']+=' Step805 is a two-body non-measurability existence proof for raw ingredients, not a changed Boolean card, conditional family information, positive-support null or recovered bit. Target histogram changes.792CONTROL_ORDER_MISSED/scaled and790INCREMENTAL_INFORMATION_UNIDENTIFIED remain;799/802 are not cured. No Eye access, source/null design, family cohort, histogram extension,882 test or recovery credit.'
        node['next']='With new direction, prove whether conflict-position pairs plus source-repeat and literal masks reconstruct native maximal windows without full symbol names; no minimality claim from the single switch.'
        node['evidence'] += [dict(path='notes/NATIVE_SEGMENTATION_REDTEAM_20261101.md',label='Step805 independent native segmentation replication, proof and scope'),dict(path='results/native_segmentation_redteam_20261101/INDEPENDENT_SEAL.json',label='Independent complete-output seal before historical code'),dict(path='results/native_segmentation_redteam_20261101/COMPARISON.json',label='8836tiny and2native literal historical comparisons;0disagreements')]
        p.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')

if __name__=='__main__':
    if sys.argv[1]=='receipts': receipts()
    elif sys.argv[1]=='fold': fold()
    elif sys.argv[1]=='shared': shared()
