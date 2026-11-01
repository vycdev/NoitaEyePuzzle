"""Export already checked certificates and bounded delivery metadata only."""
import os,signal,faulthandler,json,hashlib,time
from pathlib import Path
signal.alarm(0); faulthandler.enable(); print('DELIVERY_ENTRY842',flush=True)
D=Path(__file__).resolve().parent
os.environ.update(TMPDIR=str(D/'generated/tmp'),XDG_CACHE_HOME=str(D/'generated/cache'))
def read(name): return json.loads((D/name).read_text())
def write(name,x): (D/name).write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
export_labels=0
for route in ('A','B'):
    domains={}
    with (D/f'generated/pilot_{route}/REPORT.md').open() as f:
        for line in f:
            # Byte-prefix classification does not re-check native label values.
            if line.startswith('["center",'):
                z=json.loads(line); N,n,i,x=z[1:5]
                domains.setdefault((N,n),dict(N=N,n=n,wires=[],certificates={}))['wires'].append(x)
                export_labels+=2*len(x) # selected-array parse and export
            elif line.startswith('["certificate",'):
                z=json.loads(line); N,n,ch,cert=z[1:]
                domains[N,n]['certificates'][ch]=cert
    write(f'TINY_CERTIFICATES_{route}.json',list(domains.values()))
manifest={}
for p in sorted((D/'generated').rglob('*')):
    if p.is_file():
        raw=p.read_bytes()
        manifest[str(p.relative_to(D))]=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
write('GENERATED_MANIFEST.json',dict(files=manifest,file_count=len(manifest),
    bytes=sum(v['bytes'] for v in manifest.values())))
a=read('ACCOUNTING.json'); h=read('HISTORICAL_COMPARISON.json')
used=h['label_checks_including_own_full_report_reparse']+export_labels
assert used<200000
a.update(postseal_comparison_labels=h['label_checks_including_own_full_report_reparse'],
    certificate_export_labels=export_labels,delivery_reserve_used=used,
    delivery_reserve_remaining=200000-used,
    conservative_inclusive_labels=5425155,
    actual_labels_with_comparison_export=a['actual_scientific_meters']['labels']+used,
    parser_consumer_inclusive_upper=750000,graph_inclusive_upper=50000,
    transition_inclusive_upper=500000,pair_inclusive_upper=60000,
    incidence_inclusive_upper=150000,generated_byte_upper=80000000,
    generated_bytes=sum(v['bytes'] for v in manifest.values()),
    original_core_component_label_estimate=4800000,actual_core_labels=5208430,
    component_estimate_miss=408430,
    component_miss_qualification='Retained planning failure; no main authorization or cadence renewal.',
    explicit_scientific_repairs=0,unexpected_control_or_pilot_failures=0,
    failed_required_gates=['pre-main physical reserve','pre-main labels','core component label estimate'],
    historical_certificate_check_physical_rows=0,
    duplicated_physical_rows_in_report_checks=0)
write('DELIVERY_ACCOUNTING.json',a)
forecast=read('FAILED_PRE_MAIN_FORECAST.json')
ma=read('generated/pilot_A/METERS.json'); mb=read('generated/pilot_B/METERS.json')
forecast['separate_operation_forecasts']={k:a['actual_scientific_meters'][k]+2*(ma[k]+mb[k])
    for k in ('transitions','pairs','incidences','graph','parser')}
forecast['operation_caps']=dict(transitions=1200000,pairs=100000,incidences=2500000,graph=1000000,parser=2000000)
bytesA=sum(v['bytes'] for k,v in manifest.items() if k.startswith('generated/pilot_A/'))
bytesB=sum(v['bytes'] for k,v in manifest.items() if k.startswith('generated/pilot_B/'))
forecast['generated_byte_forecast']=sum(v['bytes'] for v in manifest.values())+2*(bytesA+bytesB)+1000000
forecast['generated_byte_cap']=80000000
forecast['component_label_estimate_failed']=True
write('FAILED_PRE_MAIN_FORECAST.json',forecast)
write('FINAL_VERDICT.json',dict(status='USEFUL_PARTIAL_REQUIRED_RESERVE_BLOCK',
    replication_complete=False,proof_and_cold_reconstruction_agree=True,
    historical_certificates_pass=True,full_physical_mutants_complete_and_detected=True,
    controls_pass=16,controls_total=16,main='NOT_RUN',independent_main_rebuild='NOT_RUN',
    cadence='COMPLETED837/NEXT_DUE842 remains unresolved',
    main_blocker='Literal required forecast128842 exceeds100000; no silent amendment.',
    accounting_qualification='Core component estimate understated by408430labels; own doubled label forecast also fails.',
    readable_eye_text=False,eye_input_access=False,gate_unused=True,
    cpu_inclusive_upper=300,labels_inclusive_upper=5425155,physical=64614,
    next='Prove finite-delay and termination lower bounds for causal single-error correction, charging every final output label.'))
print(json.dumps(dict(export_labels=export_labels,reserve_remaining=200000-used,
    generated_files=len(manifest),generated_bytes=sum(v['bytes'] for v in manifest.values()),
    final='USEFUL_PARTIAL_REQUIRED_RESERVE_BLOCK'),sort_keys=True),flush=True)
