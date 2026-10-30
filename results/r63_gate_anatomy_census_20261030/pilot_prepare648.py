import json,pathlib,sys
import census648 as C
packets=list(C.load_selected()); by={}
for p in packets:
 t=p['trial'];by.setdefault(t,{})[p['id']]=p
for t,ps in by.items():
 p=ps['R_6_3'];source=json.loads(pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/action_strength_dose_v2_20261030/reused611/vendor/results/fingerprint_catalogue_20261029/PROTOCOL.json').read_text())['source']['books'][t%9]
 assert p['book']['id']==source['book'] and p['language']==source['language']
take=[]
for lang in ('en','fi'):take.extend(sorted(t for t,p in by.items() if p['R_6_3']['language']==lang)[:2])
chosen=[p for p in packets if p['trial'] in take]
(C.G/'pilot_packets.jsonl').write_text(''.join(json.dumps(p)+'\n' for p in chosen))
(C.G/'pilot_jobs.json').write_text(json.dumps([{'id':a,'stage':'confirmation','trial':t} for t in take for a in ('K0','R_6_3')],indent=2)+'\n')
(C.ROOT/'PILOT_INPUT.json').write_text(json.dumps({'trials':take,'carriers':12,'source_list_verified_all_blocks':512},indent=2)+'\n')
