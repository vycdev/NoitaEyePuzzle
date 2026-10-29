import hashlib,itertools,math,random,time,json
from audit import train,score,anonymous
from barrier import main,finalizer
main(); m=train([[0,1,2,3]*1000],4,3); wins=[0,0]
for i in range(64):
 r=random.Random(219001000+i); start=r.randrange(4); x=[(start+j)%4 for j in range(137)];y=x.copy();r.shuffle(y)
 def scalar(b,o):
  terms=[score(m,[[p[v] for v in b]],o) for p in itertools.permutations(range(4))]; mx=max(terms); return mx+math.log(sum(math.exp(v-mx) for v in terms)/24)
 for o in (2,3):
  a,b=scalar(x,o),scalar(y,o); assert abs(a-anonymous(m,[x],o))<1e-9 and abs(b-anonymous(m,[y],o))<1e-9; wins[o-2]+=a>b
assert min(wins)>=52
m=train([[0,1,0]],3,3);assert score(m,[[2]],3)==-math.inf
raw=b'pinned'; pin=hashlib.sha256(raw).hexdigest();assert hashlib.sha256(raw+b'x').hexdigest()!=pin
assert finalizer({'barrier':True,'corrupt':hashlib.sha256(raw+b'x').hexdigest()!=pin})=='STOP'
r=random.Random(9); m=train([[r.randrange(8) for _ in range(10000)]],8,3); t=time.monotonic()
for _ in range(4):
 x=[r.randrange(8) for _ in range(137)]; y=x.copy();r.shuffle(y)
 for o in (2,3):anonymous(m,[x],o);anonymous(m,[y],o)
secs=time.monotonic()-t; forecast=secs/4*64*7+120
assert forecast<5400
print(json.dumps({'scalar_capability_wins':wins,'benchmark_A8_four_pairs':secs,'conservative_forecast_seconds':forecast,'result':'PASS'}))
