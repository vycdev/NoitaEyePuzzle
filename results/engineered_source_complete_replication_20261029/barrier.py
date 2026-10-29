import json,pathlib,random,tempfile
from core import encode,decode
from detector import detect
from score import structures,FLOORS
from validate import independent_structure,physical,checks
from finalizer import append,seal
R=pathlib.Path(__file__).parent
p='/Users/vycdev/code/NoitaEyePuzzle-lane2/results/tc_late_onset_20261029/generated/confirm_packets.jsonl'
for line in open(p):
 q=json.loads(line)
 if q['id']=='TB3' and not q.get('control',False):break
k=dict(q['key'],id='TB3');S=q['S'];H=detect(S);a=structures(S,H);assert all(a['hits'].values());physical(k,q['pt'],S);checks(S,H)
# Global face renaming is a legal deck change, preserving all bijective structure.
perm=list(range(83));random.Random(247900011).shuffle(perm)
k2=dict(k,deck=[perm[x] for x in k['deck']]);S2=[encode(k2,w) for w in q['pt']];h2=detect(S2);b=structures(S2,h2)
physical(k2,q['pt'],S2);checks(S2,h2)
for name in FLOORS:assert a[name]==b[name],(name,a[name],b[name])
# Same legal key, independent artificial source, is a breaking control.
r=random.Random(247900012);pt=[[r.randrange(len(k['read'])) for _ in w] for w in q['pt']];S3=[encode(k,w) for w in pt];h3=detect(S3);c=structures(S3,h3)
physical(k,pt,S3);checks(S3,h3)
for name in FLOORS:assert a['hits'][name] and not c['hits'][name],(name,a[name],c[name])
for s,h,v in [(S,H,a),(S2,h2,b),(S3,h3,c)]:
 z=independent_structure(s,h)
 assert all(v[n]==x for n,x in z.items()),(v,z)
# Exercise the actual output and finalizer paths, including distinct failure routes.
D=R/'generated';D.mkdir(exist_ok=True);path=D/'barrier.jsonl'
with path.open('w') as f:
 for i in range(3):append(f,dict(uid=str(i),value=i))
assert seal(path,['0','1','2'])['count']==3
original=path.read_bytes();lines=original.splitlines(keepends=True)
fixtures={'missing':b''.join(lines[:2]),'duplicate':original+lines[0], 'truncated':original[:-1], 'corrupt':original.replace(b'"value":1',b'"value":9')}
for name,blob in fixtures.items():
 path.write_bytes(blob)
 try:seal(path,['0','1','2'])
 except (ValueError,KeyError,json.JSONDecodeError):pass
 else:raise AssertionError(name)
path.write_bytes(original)
(R/'BARRIER.json').write_text(json.dumps(dict(status='PASS',structure_baseline={x:a[x] for x in FLOORS},renamed={x:b[x] for x in FLOORS},broken={x:c[x] for x in FLOORS},all_six_independently_recounted=True,legal_physical_packets=3,finalizer_routes=list(fixtures)),indent=2)+'\n')
print('barrier controls pass', {x:a[x] for x in FLOORS},{x:c[x] for x in FLOORS})
