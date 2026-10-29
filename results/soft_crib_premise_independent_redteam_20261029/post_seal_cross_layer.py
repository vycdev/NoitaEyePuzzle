#!/usr/bin/env python3
# Supplemental regression developed after scientific seal, not credited to the pilot.
import importlib.util,json,pathlib
r=pathlib.Path(__file__).parent;s=importlib.util.spec_from_file_location('step300',r/'rebuild.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
bodies={name:[10+2*i,11+2*i] for i,name in enumerate(m.NAMES)};bodies['east1']=[1,2];bodies['west1']=[1,2];bodies['east2']=[3,4]
row={'id':'P01','i':1,'j':2,'start':1,'end':2,'other_start':0,'other_end':1,'length':1,'arrows':[[2,3]]}
x=m.assemble(bodies,[row]);m.validate(json.loads(json.dumps(x)),x)
o=x['origins'];opening=next(q for q in o if q['id']=='opening:east1:west1');passage=next(q for q in o if q['id']=='P01');a,b=1,4
assert (a,b) not in m.pairs(m.bfs(m.active(o,set(opening['premises']))))
enabled=set(opening['premises']+passage['premises']);es=m.active(o,enabled);assert (a,b) in m.pairs(m.bfs(es));assert m.path(es,a,b)==[1,3,4]
(r/'POST_SEAL_CROSS_LAYER.json').write_text(json.dumps({'pass':True,'path':[1,3,4],'timing':'post-seal; not pilot credit'},sort_keys=True,indent=2)+'\n')
