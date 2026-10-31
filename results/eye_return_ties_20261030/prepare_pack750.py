from common750 import *
p=P/'common750.py';s=p.read_text();needle="START=datetime.datetime.fromisoformat('2026-10-30T22:24:23+00:00');PY='/Users/vycdev/eyeloop/venv/bin/python'";replacement=needle+'''
raw_load=load
def load(p):
 x=raw_load(p)
 if isinstance(x,dict) and x.get('_kind')=='step750_group_parts':
  base=pathlib.Path(p).parent;groups={}
  for n in x.pop('_group_parts'):
   z=raw_load(base/n);assert not groups.keys()&z.keys();groups.update(z)
  expected=x.pop('_canonical_hash');x.pop('_kind');x['groups']=groups;assert objsha(x)==expected
 return x
'''
assert needle in s;p.write_text(s.replace(needle,replacement))
