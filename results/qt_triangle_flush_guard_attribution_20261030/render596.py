#!/usr/bin/env python3
import datetime,hashlib,json,pathlib,shutil
P=pathlib.Path(__file__).resolve().parent; G=P/'generated'; ROOT=P.parents[1]
def j(p):return json.loads(p.read_text())
pilot=j(G/'pilot_summary.json');main=j(G/'main_summary.json')
for stage,x in [('PILOT',pilot),('MAIN',main)]:
 (P/(stage+'_SUMMARY.json')).write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
(P/'REBUILD.json').write_text((G/'rebuild_receipt_corrected.json').read_text())
control={'toy':j(G/'controls.json'),'repair':j(G/'extra_controls.json'),'segments':j(G/'segment_controls.json'),'physical':j(G/'physical_check.json'),'physical_pair':j(G/'physical_pair_check.json'),'empty_rebuild':j(G/'empty_rebuild_receipt.json'),'detector_harness':j(G/'harness.json'),'empty_failure':j(G/'finalizer_controls.json'),'qualification':'The two 1,027-character packets are label conjugates, with F-only position 16 and G-only position 17 in a chosen triangle; these are sensitivity checks, not independent population power.'}
(P/'CONTROLS.json').write_text(json.dumps(control,sort_keys=True,indent=2)+'\n')
lines=['| Cell | Language | Baseline hits, support sum | F-only hits, sum | G-only hits, sum | F ∪ G hits, sum | Matched K0 F/G/union hits |','|---|---|---:|---:|---:|---:|---:|']
def fmt(v):return f"{v['floor_hits']}, {v['support_sum']}"
for r in main:
 vals=[fmt(r['baseline'])]+[fmt(r[k+'_redetected']) for k in ('F','G','union')]
 k0='/'.join(str(r['matched_k0_'+k+'_redetected']['floor_hits']) for k in ('F','G','union'))
 lines.append(f"| {r['cell']} | {r['language'].upper()} | {' | '.join(vals)} | {k0} |")
table='\n'.join(lines)
lines=['| Cell | Language | Potential | Retained | Lost | F-only | G-only | Both | Neither | Unclassified | Lost with missing edge |','|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
for r in main:
 u=r['units'];vals=[u.get(k,0) for k in ('potential','retained','lost','F_only','G_only','both','neither','unclassified','missing_passage')]
 lines.append('| '+r['cell']+' | '+r['language'].upper()+' | '+' | '.join(str(x) for x in vals)+' |')
unit_table='\n'.join(lines)
(P/'MAIN_TABLE.md').write_text(table+'\n\n'+unit_table+'\n')
# Exact same renderer is used for the complete pilot and can be checked against the saved summary.
lines=['| Cell | Lang | n | Baseline hits | Baseline support sum | F / G / union support sums | Lost F / G / both / neither / unclassified |','|---|---|---:|---:|---:|---:|---:|']
for r in pilot:
 u=r['units']; sums='/'.join(str(r[x+'_redetected']['support_sum']) for x in ('F','G','union')); losses='/'.join(str(u.get(x,0)) for x in ('F_only','G_only','both','neither','unclassified'))
 lines.append(f"| {r['cell']} | {r['language'].upper()} | {r['n']} | {r['baseline']['floor_hits']} | {r['baseline']['support_sum']} | {sums} | {losses} |")
(P/'PILOT_TABLE.md').write_text('\n'.join(lines)+'\n')
# Manifest includes bulk inputs, old failed/fixed runs and empty-storage rebuild; never inspect external paths here.
files=[]
for f in sorted(G.rglob('*')):
 if f.is_file():files.append({'path':str(f.relative_to(ROOT)),'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()})
(P/'GENERATED_MANIFEST.json').write_text(json.dumps({'files':files,'reproduction':'REPRODUCE.md'},indent=2,sort_keys=True)+'\n')
print(json.dumps({'pilot_rows':len(pilot),'main_rows':len(main),'generated_files':len(files),'generated_bytes':sum(x['bytes'] for x in files)}))
