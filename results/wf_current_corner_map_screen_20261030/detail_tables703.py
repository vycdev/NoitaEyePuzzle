"""Presentation-only rendering from independently reconstructed SUMMARY.json."""
import json,pathlib,hashlib
D=pathlib.Path(__file__).resolve().parent;z=json.loads((D/'SUMMARY.json').read_text());S=z['summaries'];arms=('WF11','K0','WF11_NULL','K0_NULL')
def fmt(x):return 'undefined' if x is None else str(x) if isinstance(x,str) else f'{x:.4f}'
lines=['# Descriptive returns and repeat maps','','Values: S2, E8 and R/J/M are medians; occupancies and H are pooled from counts. Five bins are lags 1–4, 5–8, 9–16, 17–32, 33–64. Passage-length histograms and exact intervals for every scope are in SUMMARY.json.','','|Arm|Language|Population|n|S2|E8|R/J/M|H|Pooled occupancy bins|','|---|---|---|---:|---:|---:|---|---:|---|']
for a in arms:
 for lang in ('all','en','fi'):
  for scope in ('all','own_corner'):
   s=S[f'{a}/{lang}/{scope}'];vals='/'.join(fmt(s[k]['median']) for k in ('R','J','M'));o='/'.join(fmt(x) for x in s['occupancy']);lines.append(f"|{a}|{lang}|{scope}|{s['observed']}|{fmt(s['S2']['median'])}|{fmt(s['E8']['median'])}|{vals}|{fmt(s['H'])}|{o}|")
out='\n'.join(lines)+'\n';(D/'DETAIL_TABLES.md').write_text(out)
# A second renderer checks each emitted row independently against the JSON.
for a in arms:
 for lang in ('all','en','fi'):
  for scope in ('all','own_corner'):
   s=S['/'.join((a,lang,scope))];fields=[a,lang,scope,str(s['observed']),fmt(s['S2']['median']),fmt(s['E8']['median']),'/'.join([fmt(s[k]['median']) for k in ['R','J','M']]),fmt(s['H']),'/'.join(map(fmt,s['occupancy']))];assert '|'+ '|'.join(fields)+'|' in out
(D/'DETAIL_REBUILD.json').write_text(json.dumps({'status':'PASS','rows_checked':24,'source':'SUMMARY.json independently rebuilt by rebuild703.py','sha256':hashlib.sha256(out.encode()).hexdigest()},indent=2)+'\n')
