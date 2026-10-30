from curve import *
clock('before empty-destination reconstruction and witness replay')
new=G/'rebuild_empty';assert not new.exists();new.mkdir()
records=json.loads((O/'MAIN_RECORDS.json').read_text());res=finalize(records,'generated/rebuild_empty/curve.json');table(res,'generated/rebuild_empty/curve.md')
assert res==json.loads((O/'MAIN_CURVE.json').read_text());assert (new/'curve.md').read_bytes()==(O/'MAIN_CURVE_TABLE.md').read_bytes()
checks=[]
for record in records:
 label=record['label'];_,seed,level=label.split('_');seed=int(seed);level=int(level);p,k=plant(seed)
 assert p==json.loads((O/record['input_path']).read_text());assert fixed(k,set(range(level)),True)==json.loads((O/record['fixed_path']).read_text());replay(k,p)
 out=json.loads((O/record['seal']['path']).read_text());row=dict(label=label,regenerated=True,generating_replay=True,status=out['status'])
 if out['status']=='SAT':
  t=time.monotonic();selected=out['key'];replay(selected,p);assert agrees(selected,fixed(k,set(range(level)),True));assert all(encrypt(selected,b['pt'])==b['ct'] for b in p['known']);row.update(verification_seconds=time.monotonic()-t,matching_unknown_actions=sum(selected['U'][a]==k['U'][a] for a in range(level)),matching_deck=selected['D']==k['D'])
 checks.append(row)
p,k=plant(364010000);pilot=json.loads((O/'PILOT_RECORDS_364.json').read_text())[0];assert p==json.loads((O/pilot['input_path']).read_text());assert fixed(k,{0},True)==json.loads((O/pilot['fixed_path']).read_text());replay(k,p);assert k==json.loads((G/'pilot_truth.json').read_text())
save('VALIDATION.json',dict(empty_destination_rebuild='PASS identical complete JSON and table',pilot_regeneration='PASS',cases=checks))
clock('checkpoint empty rebuild and physical replay')
