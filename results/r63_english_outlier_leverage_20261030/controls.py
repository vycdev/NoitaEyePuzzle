#!/Users/vycdev/eyeloop/venv/bin/python
import json,math,pathlib,random,traceback
import counters as c
D=pathlib.Path(__file__).resolve().parent
checks={}
def test(name,f):
 try:f();checks[name]='PASS'
 except Exception:checks[name]=traceback.format_exc();raise

def fixtures():
 s=[[0,0,1],[1,2],[0,1,2,2]];o=(1,0,2);h=[]
 a,b=c.sparse(s,h,o);x,y=c.dense(s,h,o);assert a==x and abs(a-79)<1e-12,(a,x);assert abs(b-y)<1e-12
 # repeat masks are half-open, overlapping spans form a union
 h=[{'i':0,'j':1,'start':1,'end':3,'other_start':0,'other_end':2},{'i':0,'j':2,'start':2,'end':3,'other_start':2,'other_end':3}]
 assert c.exclusions(s,h,o)==[{0,1,2},{0,1},{0,1,2}]
 assert c.sparse([[],[]],[],(0,0))==(None,None)
 assert c.sparse([[0],[1,1]],[],(0,0))[0]==-4/3
 assert c.dense([[0],[1,1]],[],(0,0))[0]==-4/3
 assert c.ranks([1,1,4,7,7])==[1.5,1.5,3,4.5,4.5]
 assert c.correlation([1]*83,list(range(83))) is None

def fuzz():
 rng=random.Random(668)
 for _ in range(100):
  s=[[rng.randrange(8) for t in range(rng.randrange(1,30))] for i in range(9)];o=tuple(rng.randrange(len(x)+1) for x in s);a=c.sparse(s,[],o);b=c.dense(s,[],o)
  assert a[0]==b[0] and (a[1] is None and b[1] is None or abs(a[1]-b[1])<1e-12)

def mutants():
 # Exercise production inputs so opening and repeat masks affect different endpoints.
 s=[[0,1,0,2,3],[0,2,1,3,2],[3,3,0,1,2],[1,1,2,0,3]];o=(1,1,1,1)
 h=[{'i':0,'j':1,'start':1,'end':3,'other_start':1,'other_end':3}]
 base=c.sparse(s,h,o); assert base!=c.sparse(s,[],o)
 assert base[0]!=c.sparse(s,h,(2,1,1,1))[0]
 assert base[0]!=0 # omitted all cross terms
 # Wrong role: move one body across E/W groups.
 rng=random.Random(22); role=[[rng.randrange(8) for _ in range(20)] for _ in range(4)]
 swapped=[role[1],role[0],role[2],role[3]]
 assert c.sparse(swapped,[],o)[1]!=c.sparse(role,[],o)[1]
 # Untied ordinal ranks alter a tied histogram correlation.
 a=[0,0,1,2];b=[0,1,0,2];assert c.correlation(a,b)!=1

test('hand_fixtures',fixtures);test('random_cross_route',fuzz);test('mask_role_cross_rank_mutants',mutants)
(D/'CONTROLS_PARTIAL.json').write_text(json.dumps(checks,indent=2)+'\n')
print(checks)
