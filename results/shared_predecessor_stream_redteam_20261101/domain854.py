"""Own expansion of disclosed literal recipes; no historical imports or physics."""
from itertools import product

TINY = ((4,2,2),(5,2,2),(6,3,3),(6,2,3))
NATIVE = ((27,27),(30,30),(27,30))

def spec(n,a,b,p,w,names=None,feedback='global'):
    return {'N':n,'A':[a,b],'p':p,'word':[list(e) for e in w],
            'names':list(range(n)) if names is None else list(names),'feedback':feedback}

def row(key,bodies,relation='none',kind='base'):
    return {'id':key,'kind':kind,'relation':relation,'bodies':bodies}

def fixtures():
    def s(p,w,n=4,a=2,b=2,**kw): return spec(n,a,b,p,w,**kw)
    w=[[0,0],[1,0],[0,0]]; z=[[0,0],[1,1],[0,0]]
    cp=[[0,0],[0,1],[0,0]]; named=[[0,0],[1,1],[0,1],[1,0]]
    return [row('f00-empty',[s(0,[]),s(0,[])],'same','fixture'),
      row('f01-nochange',[s(0,[[0,0]]),s(0,[[0,0]])],'same','fixture'),
      row('f02-feedback',[s(0,w),s(0,w,feedback='own')],'feedback_effect','fixture'),
      row('f03-feedback-empty',[s(0,[]),s(0,[],feedback='own')],'same','fixture'),
      row('f04-feedback-onevoice',[s(1,[[0,0]]*3,n=6),s(1,[[0,0]]*3,n=6,feedback='own')],'same','fixture'),
      row('f05-copy-fails',[s(0,cp),s(2,cp)],'copy_nonbijective','fixture'),
      row('f06-full-reset',[s(1,z,n=6),s(1,z,n=6)],'same','fixture'),
      row('f07-prefix',[s(1,z,n=6),s(1,z+[[1,0],[0,1]],n=6)],'prefix','fixture'),
      row('f08-three-bin',[s(1,[[0,0]]*4,n=6),s(1,[[0,0]]*4,n=6)],'three_bin','fixture'),
      row('f09-other-source',[s(0,w),s(0,[[0,0],[1,1],[0,0]])],'other_source','fixture'),
      row('f10-transport',[s(0,named,n=5),s(4,named,n=5,names=[4,3,2,1,0])],'transport','fixture'),
      row('f11-copy-empty',[s(0,[]),s(2,[])],'empty_copy','fixture')]

def catalogue():
    result=[]
    for n,a,b in TINY:
        letters=[(v,x) for v,aa in enumerate((a,b)) for x in range(aa)]
        for p in range(n):
            for length in range(3):
                for k,w in enumerate(product(letters,repeat=length)):
                    result.append(row(f't{n}-{a}-{b}-p{p}-l{length}-w{k}',[spec(n,a,b,p,w)]))
    for a,b in NATIVE:
        words=[[],[(0,0)],[(j%2,0 if j//2==0 else (a,b)[j%2]-1) for j in range(4)]]
        for v,aa in enumerate((a,b)):
            words.append([(v,x) for x in range(aa) for _ in range((82-x)//aa+2)])
        for k,w in enumerate(words):
            result.append(row(f'n83-{a}-{b}-recipe{k}',[spec(83,a,b,0,w)]))
    return result+fixtures()

def small():
    return [row('m-empty',[spec(4,2,2,0,[])]),
      row('m-multi',[spec(4,2,2,0,[[0,0],[1,0],[0,0]])]),
      row('m-unequal',[spec(6,2,3,0,[[1,2],[0,1],[1,0],[0,0]])]),
      fixtures()[0],fixtures()[5],fixtures()[10]]

def census(rows):
    bodies=[s for r in rows for s in r['bodies']]
    return dict(rows=len(rows),base=sum(r['kind']=='base' for r in rows),
      bodies=len(bodies),events=sum(len(s['word']) for s in bodies),
      empty=sum(not s['word'] for s in bodies),
      epsilon_events=sum(max(1,len(s['word'])) for s in bodies),
      sum_N=sum(s['N'] for s in bodies),
      pairs=sum(max(map(lambda s:len(s['word']),r['bodies'])) for r in rows if len(r['bodies'])==2))
