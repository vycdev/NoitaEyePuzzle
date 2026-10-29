import hashlib,json,sys,pathlib
p=pathlib.Path('results/static_bias_redteam_completion_20261029'); lane=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2'); gen=lane/'results/finite_m_card_s2_20261029/generated'; manifest=json.loads((gen.parent/'GENERATED_MANIFEST.json').read_text())['files']
for name in ['main_packets.jsonl','main_scores.jsonl']:
 path=gen/name; x=next(x for x in manifest if x['path'].endswith('/'+name)); assert hashlib.sha256(path.read_bytes()).hexdigest()==x['sha256']
sys.path.insert(0,str(lane/'scripts'));import marathon8b_card_20261029 as C
saved={(x['law'],x['trial']):x for x in map(json.loads,(gen/'main_scores.jsonl').read_text().splitlines())}; out=[]
for q in map(json.loads,(p/'generated/detector_packets.jsonl').read_text().splitlines()):
 v,_=C.score(q); old=saved[('m8',q['trial'])]; keys=['passages','extras','max_offsets','closures','closure_status','noncommuting','triangle_agreements','triangle_failures','hits','joint']; differences={k:[v[k],old[k]] for k in keys if v[k]!=old[k]}; out.append({'trial':q['trial'],'hit_replay':q['saved_hits_match'],'differences':differences})
(p/'DETECTOR_VALIDATION.json').write_text(json.dumps(out,indent=2)+'\n');print(len(out),sum(x['hit_replay'] and not x['differences'] for x in out))
