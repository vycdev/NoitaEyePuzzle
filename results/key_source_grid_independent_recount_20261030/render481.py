#!/usr/bin/env python3
"""Deterministic numerical prose, frozen before the included pilot."""
import json, pathlib, sys
p=pathlib.Path(__file__).resolve().parent
x=json.loads((p/'generated/measurements.json').read_text())
lines=['# Independent numerical recount','',f"Authoritative stop: {x['authoritative_stop']}; Stage 4: {x['stage4']}.",'','## Calibration observations','', '|Candidate|Step|Key|Path|Dose|Median S2|First 8|Last 8|Eligible|','|---:|---:|---|---|---:|---:|---:|---:|---|']
for z in x['calibration']:
 lines.append('|'+ '|'.join(str(z[k]) for k in ('candidate','step','key','path','dose','median','first','last','eligible'))+'|')
lines+=['','## Cell summaries','', '|Stage/cell|n|S2 median [independent 95%]|E8 median [independent 95%]|Joint [exact 95%]|Corner|Floor hits|First return 1–4 events/risk|5–8 events/risk|H|','|---|---:|---|---|---|---:|---|---|---|---:|']
for key,z in x['aggregate'].items():
 lines.append(f"|{key}|{z['n']}|{z['S2']} {z['intervals']['S2']}|{z['E8']} {z['intervals']['E8']}|{z['joint']} {z['joint_interval']}|{z['corner']}|{z['floor_hits']}|{z['events_1_4']}/{z['risk_1_4']}|{z['events_5_8']}/{z['risk_5_8']}|{z['H']}|")
text='\n'.join(lines)+'\n'
(p/'generated/numerical_report.md').write_text(text)
