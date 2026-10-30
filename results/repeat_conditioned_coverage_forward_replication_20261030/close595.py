import json,hashlib,random,statistics,math,datetime
from pathlib import Path
import main595 as m
P=m.P;G=m.G;m.clock('closeout stage start')
summary=json.loads((G/'SUMMARY.json').read_text());rows=json.loads((G/'rows.json').read_text());out={};rng=random.Random(595999999)
for source in ('factory','U3'):
 for family in ('K0','TC6'):
  key=source+'/'+family+'/carrier';a=summary[key]; subsets={}
  for lang in ('en','fi'):
   x=[r for r in rows if r['source']==source and r['family']==family and r['kind']=='carrier' and r['language']==lang];vals=[r['lengths']['24']['conditioned_positions'] for r in x];boot=[statistics.median([vals[rng.randrange(len(vals))] for _ in vals]) for _ in range(1000)];subsets[lang]={'n':len(vals),'band':m.qr(vals),'median_bootstrap_95':m.qr(boot)[::2]}
  def position(v,band):return 'BELOW' if v<band[0] else 'ABOVE' if v>band[2] else 'WITHIN'
  band=[round(v*867) for v in a['24']['conditioned']['band']];raw=[round(v*867) for v in a['24']['raw']['band']];rate=a['24']['rate']['band']
  out[key]={'raw_867':raw,'conditioned_867':band,'eligible_pairs_band':a['24']['eligible_pairs']['band'],'rate_band':rate,'published_placement':{'raw':position(604,raw),'conditioned':position(254,band),'rate':position(23/83436,rate)},'rho':a['rho'],'language':subsets}
packets=[json.loads(x) for x in (G/'main_packets.jsonl').read_text().splitlines()];nulls=[r for r in rows if r['kind']=='null'];out['diagnostics']={'packets':len(packets),'structural_attempts_max':max(x['source_attempts'] for x in packets),'null_attempts_max':max(max(x['null_attempts']) for x in nulls),'all_original_physical_roundtrips':True,'proxy_supported':summary['proxy_supported'],'synthetic_summary_sha256':hashlib.sha256((G/'SUMMARY.json').read_bytes()).hexdigest()}
m.save(P/'TABLES.json',out);m.save(P/'SUMMARY.json',summary)
manifest={}
for f in sorted(G.rglob('*')):
 if f.is_file():
  b=f.read_bytes();manifest[str(f.relative_to(G))]={'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
deps=[m.F/'results/k0_source_s2_matched_ladder_20261030/source.cjs',m.F/'results/k0_source_s2_matched_ladder_20261030/tc109.cjs',Path('/Users/vycdev/code/NoitaEyePuzzle-lane9/results/lf4_k0_fresh_replication_20261030/encoders.cjs'),m.F/'results/marathon18_late_resync_20261029/encoders.cjs']
m.save(P/'MANIFEST.json',{'generated':manifest,'dependencies':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in deps},'regeneration':'Run controls, pilot, main, replay, close595.py in that order using the commands in the report in a fresh empty generated directory; retained failed-attempt files are historical receipts.'});m.clock('closeout tables checkpoint');print(json.dumps(out,indent=2))
