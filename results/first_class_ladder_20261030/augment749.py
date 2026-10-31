"""LATE_DESCRIPTIVE phase/censoring table from already-sealed rows."""
import json,statistics
from runtime749 import ROOT,read

def prose(rows,tables):
    s='\n## Observed pipeline phases and calibration\n\n'
    s+='|Cell|Reached SAT calls|Encoding caps|Pre-snapshot caps|NOT_RUN|\n|---|---:|---:|---:|---:|\n'
    for cell in ['EYE','D1','D2','A4S4','M3S4','D3','N13']:
        rs=[r for r in rows if r['cell']==cell]
        search=sum('solving' in r.get('layers',{}) for r in rs)
        enc=sum(r['status']=='CAPPED_BY_ENCODING' for r in rs)
        boot=sum(r.get('active')=='interpreter_imports' and bool(r.get('output')) for r in rs)
        no=sum(r['status']=='NOT_RUN' for r in rs)
        s+=f'|{cell}|{search}|{enc}|{boot}|{no}|\n'
    s+='\nThus A4S4 has one measured SAT-search cap and two pre-snapshot caps. The new encoder has not demonstrated an A4 success here; the A3 restriction looks relevant in the valid EYE/D1 contrast, but the scale4 attribution remains unresolved. D1 and D2 each have two completed search cases and one pre-snapshot cap. No missing search case is treated as evidence about the search distribution.\n\n'
    cal=[]
    for r in rows+read('PILOT_ROWS.json')+[x['observed'] for x in read('SOLVER_CONTROLS.json')['rows']]:
        for when in ['calibration_before','calibration_after']:
            if when in r:cal.append(r[when])
    for workload in ['python','native']:
        xs=[v[workload]['cpu'] for v in cal]
        s+=f'{workload} calibration: {len(xs)} samples; median CPU {statistics.median(xs):.6f}s, range[{min(xs):.6f},{max(xs):.6f}]s. '
    s+='These are the fixed800000-step LCG and8 SHA256 passes over32MiB; they do not identify other-lane activity or historical core residency.\n\n'
    s+='For each forced cap with CNF active, closed-layer CPU is a lower-bound record and the unresolved CPU is an upper bound on additional CNF CPU; it also includes unmetered dispatch/startup overhead. The separate native solve-call count is zero in all four N13 encoding caps. Per-packet unresolved CPU bounds remain in ROWS.json, without assigning them a fabricated exact layer time.\n\n'
    s+='The repair list contains two preproduction no-value harness fixes and bookkeeping-only helper, cache and progress-description corrections; no solver or numerical grade was repaired after production. The late report/table displays and phase summary preserve all measured values.\n'
    return s
