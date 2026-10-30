"""Supplemental post-seal tests; not part of the frozen pre-pilot instrument."""
import copy,json,pathlib,shutil
import run432 as r
r.clock('postseal carrier control')
p=r.G/'postseal_control';shutil.rmtree(p,ignore_errors=True);p.mkdir(parents=True)
rows=json.loads((r.G/'preflight432/a/rows.json').read_text());allpass={k:True for k in r.R.FLOORS}
a=copy.deepcopy(rows);b=copy.deepcopy(rows)
for i,(x,y) in enumerate(zip(a,b)):
    x['hits']=allpass.copy();x['joint']=r.joint(x['hits'])
    y['hits']=allpass.copy()
    if i>=50:y['hits']['extras']=False
    y['joint']=r.joint(y['hits'])
for name,carrier in [('64',a),('50',b)]:
    r.write(p/('carrier'+name+'.json'),carrier)
    reload=json.loads((p/('carrier'+name+'.json')).read_text())
    assert all(x['joint']==r.joint(x['hits']) for x in reload)
    s=r.summary(reload);r.write(p/('report'+name+'.json'),s);(p/('report'+name+'.txt')).write_text(r.prose(s))
assert r.summary(a)['overall']['joint']['pass_min']==64 and r.summary(b)['overall']['joint']['pass_min']==50
assert r.summary(a)['planning']!=r.summary(b)['planning']
original=json.loads((r.G/'preflight432/a/export.json').read_text());changed=copy.deepcopy(original);changed[0]['book']['id']=1400
r.verify(changed,list(range(64))) # Validation checks language/book compatibility, not individual source assignment.
assert r.compare(original,changed)
r.write(p/'same_language_wrong_book.json',changed);r.sha(p/'same_language_wrong_book.json');assert r.compare(original,json.loads((p/'same_language_wrong_book.json').read_text()))
r.write(r.O/'POSTSEAL_CONTROLS432.json',{'coherent_serialized_carriers':'PASS 64 versus 50, rates and prose change','same_language_wrong_book':'PASS against reference identity; compatibility validator alone accepts it','timing':'post-seal; no retroactive pre-pilot credit'})
r.clock('postseal controls complete')
