import random,json,pathlib
from core import keys,legal,encode,decode,events
from detector import detect
from independent import recount,records,strip
R=pathlib.Path(__file__).parent
# repeated fixed arrows and conflicting injectivity; interval-level oracle
x=[0,1,2,3]*8;y=[4,5,6,7]*8
h=strip(x,y,0,0); assert any(z[0]==0 and z[1]==32 and z[7]==4 for z in h)
bad=y[:];bad[10]=5
assert not any(z[0]==0 and z[1]==32 for z in strip(x,bad,0,0))
fixed=[0,1,2,3]*8
assert not any(z[0]==0 and z[1]==32 and z[4]==0 for z in strip(fixed,fixed,0,0))
# Two physical source framings: persistent single-fork copy, and periodic bodies.
tb,q=keys(247900001,27);legal(q)
r=random.Random(247900002)
for trial in range(100):
 a=[r.randrange(27) for _ in range(110)];b=a[:];b[24]=(a[24]+1)%27
 sa,sb=encode(q,a),encode(q,b)
 d,runs,_=events(sa,sb)
 if any(e-s>=13 for s,e in runs):break
else: raise AssertionError('physical long-run control absent')
assert decode(q,sa)==a and decode(q,sb)==b
broken=b[:];lo,hi=next((s,e) for s,e in runs if e-s>=13);broken[lo+(hi-lo)//2]=(broken[lo+(hi-lo)//2]+1)%27
sbroken=encode(q,broken);assert decode(q,sbroken)==broken
assert not all(sa[t]==sbroken[t] for t in range(lo,hi))
# This source is intentionally repetitive; it is an instrument plant, not natural power.
w=[0]*70;cipher=encode(q,w);S=[cipher[:] for _ in range(9)]
H=detect(S); offsets={h['offset'] for h in H if (h['i'],h['j'])==(0,1)}
assert len(offsets)>=4,(len(H),sorted(offsets))
assert decode(q,cipher)==w
assert [r for r in records(H) if r[:2]==(0,1)]==[(0,1,*r) for r in sorted(strip(S[0],S[1],24,24))]
(R/'INSTRUMENT.json').write_text(json.dumps(dict(status='PASS',single_fork_trial=trial,run=[lo,hi],broken_has_original_run=all(sa[t]==sbroken[t] for t in range(lo,hi)),offsets=sorted(offsets),passages=len(H),legal_key=True,physical_roundtrips=4,independent_pair_0_1=True),indent=2)+'\n')
print('instrument controls pass',trial,[lo,hi],len(offsets),len(H))
