import json,importlib.util
from pathlib import Path
P=Path(__file__).resolve().parent;sp=importlib.util.spec_from_file_location('s',P/'step190.py');s=importlib.util.module_from_spec(sp);sp.loader.exec_module(s)
x=[0,1,2,3,0,1,4,5];y=[10,11,12,13,10,11,14,15];z={'S':[x,y],'pt':[x,x]}
def hit(start,end):
 m=dict(zip(x[start:end],y[start:end]));return {'i':0,'j':1,'offset':0,'start':start,'end':end,'other_start':start,'other_end':end,'arrows':sorted(m.items())}
a=s.analyze(z,[hit(0,6),hit(2,8)])[0]['pairs'][0];assert set(a['forced_overlap'])=={0,1,2,3} and not a['event']
b=s.analyze(z,[hit(0,4),hit(4,8)])[0]['pairs'][0];assert b['nonoverlap'] and set(b['off_overlap'])=={0,1} and not b['conflict']
c=s.analyze(z,[hit(0,4),hit(0,4)])[0]['pairs'][0];assert not c['conflict'] and set(c['forced_overlap'])=={0,1,2,3}
assert s.conflict({0:7},{1:7}) and not s.conflict({0:7},{1:8})
d=[{0:5,1:6,2:7},{0:5,1:6,2:8}];assert s.conflict(*d) and sum(d[0][k]==d[1][k] for k in d[0])==2
(P/'POSITION_FIXTURES.json').write_text(json.dumps({'overlap_forced':a,'off_overlap_reuse':b,'duplicate_window':c,'inverse_only':True,'disjoint_domains':True,'two_agreements_changed_arrow':True,'status':'PASS'},indent=2)+'\n')
