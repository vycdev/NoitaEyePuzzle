"""Post-seal administrative evidence extraction; never runs a physical kernel."""
import json,hashlib,subprocess,datetime
from pathlib import Path
D=Path(__file__).resolve().parent; ROOT=D.parents[1]
def read(name): return json.loads((D/name).read_text())
def write(name,obj): (D/name).write_text(json.dumps(obj,sort_keys=True,indent=2)+'\n')
def git(*args): return subprocess.check_output(['git','-c','pack.threads=1','-c','index.threads=1','-c','maintenance.auto=false','-c','gc.auto=0',*args],cwd=ROOT)
def pin(path):
    raw=(ROOT/path).read_bytes()
    return dict(path=path,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
                blob=git('rev-parse','HEAD:'+path).decode().strip(),
                last_commit=git('log','-1','--format=%H','--',path).decode().strip())
supervision=read('SUPERVISION.json'); assert supervision['status']=='NUMERICAL_SEAL_COMPLETE'
receipts={s:read(s+'_RECEIPT.json') for s in ('controls','coldA','coldB','M1','M2','pilot_compare','mainA','mainB','compare')}
assert all(v['status']=='PASS' for v in receipts.values())
frozen=read('FREEZE.json')
assert all(hashlib.sha256((D/name).read_bytes()).hexdigest()==sha for name,sha in frozen['source_sha256'].items())
static=read('STATIC_CHECK.json')
for name in ('coldA','coldB','M1','M2','mainA','mainB'):
    for key,value in receipts[name]['meters'].items(): assert value<=static['unit'][key]
    assert receipts[name]['measured_cpu']<=static['unit']['cpu']
assert all(receipts['controls']['meters'][k]<=static['fixed']['controls'][k] for k in receipts['controls']['meters'])
# Independent whole-byte charging: stream rereads AND hash updates are separate
# visits. Full component allowances were already charged, never refunded.
# Literal pre-outcome schema bound (row size 1303) still pays BOTH passes:
rb=140*static['row_schema_bytes']+10000; sb=3*rb+25000
all_byte_passes=4*sb+2*rb
assert all_byte_passes<static['unit']['bytes']
# Report extraction and all delivery-only reads are in the frozen fixed delivery
# allowance, rather than a second run of production/parser/C.
report=json.loads((D/'generated/mainA/report.json').read_text())
assert len(report['rows'])==140
witnesses=[]
for pair in report['pairs']:
    matching=[r for r in report['rows'] if r['spec']['N']==pair['N'] and r['spec']['A']==pair['A'] and r['spec']['name']==pair['name'] and r['spec']['law']==pair['law'] and r['spec']['pair']]
    values={r['spec']['role']:r for r in matching}
    witnesses.append(dict(pair=pair,rows={role:dict(id=r['spec']['id'],source_prefix=r['spec']['source'][:-8],
                        source_tail=r['spec']['source'][-8:],coordinate_tail=r['physical']['q'][-8:],wire_tail=r['physical']['y'][-8:]) for role,r in values.items()}))
write('WITNESSES.json',witnesses)
# Compare only the named compact S2 receipt, never historical kernels or bulk.
histpath='results/marathon48_20261101/RESULTS.json'
historical=json.loads((ROOT/histpath).read_text())
agreements=[]; discrepancies=[]
def eq(label,a,b):
    (agreements if a==b else discrepancies).append(dict(field=label,own=a,historical=b))
for own,old in [('coldA','cold_a'),('coldB','cold_b'),('mainA','main_a'),('mainB','main_b')]:
    oldcat=historical['catalogues'][old]
    h=next(x for x in oldcat['results'] if x['screen']==2)
    new=receipts[own]['result']['summary']; hs=h['summary']
    for nk,hk in [('rows','rows'),('events','events'),('epsilon','empty'),('inverse_bad','inverse_bad'),('replay_bad','replay_bad'),('doubles','doubles')]: eq(own+'/'+nk,new[nk],hs[hk])
    for p in report['pairs']:
        number=0 if p['name']=='identity' else 1
        key=f"{p['N']}/{p['A']}/{number}/{p['law']}"
        eq(own+'/'+key,'COLLISION' if p['wire_equal'] else 'LOCAL',hs['decisions'][key])
for own,old in [('M1','mutant1'),('M2','mutant2')]:
    h=next(x for x in historical['catalogues'][old]['results'] if x['screen']==2)
    c=receipts[own]['result']['c_result']; new=c['summary']; hs=h['summary']
    for nk,hk in [('rows','rows'),('events','events'),('epsilon','empty'),('inverse_bad','inverse_bad'),('replay_bad','replay_bad'),('doubles','doubles')]: eq(own+'/'+nk,new[nk],hs[hk])
    for nk,hk in [('bad','physical_bad'),('inverse_bad','source_bad')]: eq(own+'/'+nk,new[nk],h['consumer'][hk])
    eq(own+'/unchanged',c['diagnostics']['unchanged_rows'],h['consumer']['unaffected'])
assert not discrepancies
allowlist=['notes/MARATHON48_20261101.md','results/marathon48_20261101/PROOFS.md',histpath,
           'results/marathon48_20261101/MAIN_COMPARE.json','results/marathon48_20261101/FORECAST_CAP_AUDIT.json']
write('HISTORICAL_COMPARISON.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
 after_numerical_seal=supervision['numerical_seal_utc'],pins=[pin(p) for p in allowlist],
 normalized_agreements=len(agreements),discrepancies=discrepancies,fields=agreements,
 independence='Own paper, A/B/C, complete consumer and budgets frozen before detailed S2 access; headline and literal domain disclosed; one author/shared recipes/schema/parser; no historical kernel or bulk read.',
 scope='Agreement validates algebra and finite physical obstruction. Does not regrade 852 controller qualification, 838/845 partial, 857 partial or 856/859 failed; no cadence credit.'))
aggregate={k:sum(v['meters'][k] for v in receipts.values()) for k in ('occ','coord','scalar','bytes')}
write('RESULTS.json',dict(status='USEFUL_PARTIAL_ADMINISTRATIVE_RESOURCE_RULE_VIOLATION',
 scientific_status=supervision['status'],failed_obligations=['Initial read-only batch invoked six concurrent administrative exec_command calls, exceeding maximum two.',
 'Initial filename-only repository discovery included results paths outside an exact historical allowlist; no private/raw/truth/scratch content read.'],
 required_scientific_gates_failed=[],unrun_scientific_stages=[],cadence='COMPLETED852/NEXT_DUE857 unchanged; no whole-contract completion or cadence credit',
 freeze_commit='7c88a6cbce67b26965c0848d5efac09272a39e57',freeze_utc=frozen['seal_utc'],
 numerical_seal_utc=supervision['numerical_seal_utc'],
 catalogues=6,rows_per_catalogue=140,events_per_catalogue=468,epsilon_per_catalogue=12,
 planned_totals=dict(rows=840,events=2808,epsilon=72),controls=len(receipts['controls']['result']['controls']),
 baseline_complete_fixed_control_catalogues=13,additional_unused_equivalents=8,
 mutants={s:dict(summary=receipts[s]['result']['summary'],diagnostics=receipts[s]['result']['c_result']['diagnostics']) for s in ('M1','M2')},
 normalized_historical_agreements=len(agreements),instrumented_stage_sum=aggregate,
 all_stream_bytes_per_side=sum(v['bytes'] for v in receipts['mainA']['result']['seals'].values()),
 all_byte_pass_upper_bound=all_byte_passes,byte_allowance_frozen=static['unit']['bytes'],
 byte_accounting_qualification='Instrumented byte counters combine a stream read/hash under one counter increment. Independent explicit two-visit upper bound 4*stream+2*report remains below the ORIGINAL 3M per-catalogue allowance and was funded by full components; no cap expansion/refund/repaired scientific run. Full fixed/control byte allowances cover all diagnostic/error/administrative passes.',
 conservative_inclusive=supervision['charged_inclusive'],measured_child_cpu=supervision['measured_child_cpu'],measured_supervisor_cpu=supervision['measured_parent_cpu'],children_collected=supervision['collected'],children_total=len(supervision['children']),
 source_pins_unchanged=True,no_eye_access=True,readable_eye_text=False))
manifest=[]
for p in sorted((D/'generated').rglob('*')):
    if p.is_file():
        data=p.read_bytes(); manifest.append(dict(path=str(p.relative_to(ROOT)),bytes=len(data),sha256=hashlib.sha256(data).hexdigest()))
write('GENERATED_MANIFEST.json',dict(files=manifest,total_bytes=sum(x['bytes'] for x in manifest),
 note='Frozen scientific stream bytes are deterministic; UTC/PID/CPU and set-iteration order in deliberate-fault error lists are administrative and not byte-reproducible. No second run was performed.'))
print(json.dumps(dict(aggregate=aggregate,normalized_agreements=len(agreements),stream_bytes=sum(v['bytes'] for v in receipts['mainA']['result']['seals'].values()),bulk_bytes=sum(x['bytes'] for x in manifest),all_byte_pass_upper_bound=all_byte_passes),sort_keys=True))
