import json, sys
sys.argv=[sys.argv[0]]
import importlib.util
spec=importlib.util.spec_from_file_location('w','w684.py'); w=importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
msgs=json.load(open('messages.json',encoding='utf-8'))['messages']
D,H,_=w.shuffle(83,w.S0); D9,S9,_=w.shuffle(83,w.S0,stop_after=9)
res={}
for ln,L0 in [('D9',D9),('D',D)]:
  for M in [41,42]:
    for nm in w.NAMES:
      v=msgs[nm]['values']
      ta,_=w.slot_tape2(v,'A',L0,M); tz,_=w.slot_tape2(v,'Z',L0,M)
      # A = Z run on a right disk rotated by delta: slot s_A <-> slot (s_Z + delta) mod 82 for t>=2; first token too?
      ds={ (a-z)%82 for a,z in zip(ta,tz)}
      res[f'{ln}/M{M}/{nm}']=sorted(ds)
print(json.dumps(res))
ok=all(len(x)==1 for x in res.values()); print('single rotation offset per message:',ok)
# summary reserved check
s=json.load(open('out/summary.json',encoding='utf-8'))
print('settings',len(s['settings']),'any reserved',any(any(r is not None for r in x['reserved']) for x in s['settings']),'aliases',sum(1 for x in s['settings'] if x['alias_of']))
print('framing',{k:(min(v),max(v)) for k,v in s['framing_controls'].items()})
