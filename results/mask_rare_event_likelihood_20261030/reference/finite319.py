#!/usr/bin/env python3
"""Step 319 independent finite deck experiment; no predecessor executable imports."""
import collections, itertools, json, math, os, sys, time, hashlib
from fractions import Fraction
from pathlib import Path

ROOT=Path(__file__).resolve().parent
OUT=Path(os.environ.get('STEP319_OUT',str(ROOT/'generated')))
OUT.mkdir(exist_ok=True)
MASK=([1]*24+[0]*4+[1]*4+[0]*4+[1]*13)
READERS=('K0','LF3','LF4')
LAWS=('common','two','eight')
def actions(n, pair):
    def trans(p):
        x=list(range(n))
        if p is not None: x[p[0]],x[p[1]]=x[p[1]],x[p[0]]
        return tuple(x)
    return tuple(map(trans,[(None,None),((0,n-1),(0,n-1)),((0,n-1),(1,n-1)),((n-3,n-2),(n-2,n-1))][pair]))
def choices(law,t):
    mismatch = (law=='two' and t in (25,33)) or (law=='eight' and (25<=t<=28 or 33<=t<=36))
    return ((0,1),(1,0)) if mismatch else ((0,0),(1,1))
def initial(n): return (tuple(range(n)),tuple(range(n)),(0,0,0),(0,0,0),-1,-1)
# Pull representation: position -> face. Guard is a temporary position swap.
def pull_one(deck,h,last,a,kind,guard,u):
    q=a if kind=='K0' else (sum(h[-(int(kind[-1])-1):])-a)%2
    temp=list(deck)
    if guard and last!=-1 and temp[q]==last: temp[q],temp[2]=temp[2],temp[q]
    out=temp[q]
    deck=tuple(deck[u[p]] for p in range(len(deck)))
    return deck, h[1:]+(a,), out

def pull_step(st,a,b,kind,guard,us):
    d,e,hl,hr,ll,lr=st
    d,hl,ll=pull_one(d,hl,ll,a,kind,guard,us[a])
    e,hr,lr=pull_one(e,hr,lr,b,kind,guard,us[b])
    return (d,e,hl,hr,ll,lr),ll==lr

# Inverse representation: face -> location. Explicit independent guard/update arithmetic.
def loc_step(st,a,b,kind,guard,us):
    L,R,hl,hr,oldL,oldR=st
    result=[]
    for inv,h,old,x in ((L,hl,oldL,a),(R,hr,oldR,b)):
        if kind=='K0': pos=x
        elif kind=='LF3': pos=(h[1]+h[2]-x)&1
        else: pos=(h[0]+h[1]+h[2]-x)&1
        where=pos
        if guard and old>=0 and inv[old]==pos: where=2
        face=inv.index(where)
        action=us[x]
        next_inv=tuple(action.index(p) for p in inv)
        result.append((next_inv,(h[1],h[2],x),face))
    l,r=result
    return (l[0],r[0],l[1],r[1],l[2],r[2]),l[2]==r[2]

def invert(d): return tuple(d.index(i) for i in range(len(d)))
def as_loc(st): return (invert(st[0]),invert(st[1]),*st[2:])
def as_pull(st): return (invert(st[0]),invert(st[1]),*st[2:])
def census(n,pair,kind,law,guard,step,mask=MASK,limit=200000,seconds=30):
    us=actions(n,pair); states={initial(n):1}; maxstates=1; begin=time.monotonic()
    for t,z in enumerate(mask,1):
        nxt=collections.defaultdict(int)
        for st,w in states.items():
            for a,b in choices(law,t):
                new,eq=step(st,a,b,kind,guard,us)
                if a==b and st[0]!=st[1]: assert new[0]!=new[1]
                if eq==bool(z): nxt[new]+=w
        states=dict(nxt); maxstates=max(maxstates,len(states))
        if len(states)>limit or time.monotonic()-begin>seconds:
            return {'status':'UNKNOWN','tick':t,'states':len(states),'peak':maxstates}
    total=sum(states.values()); unequal=sum(w for st,w in states.items() if st[0]!=st[1]); complete=sum(w for st,w in states.items() if st[0]==st[1] and st[2]==st[3] and st[4]==st[5])
    return {'status':'PASS','numerator':total,'denominator':2**len(mask),'nonidentity_mass':unequal,'complete_state_mass':complete,'terminal_support':len(states),'nonidentity_support':sum(st[0]!=st[1] for st in states),'complete_state_support':sum(st[0]==st[1] and st[2]==st[3] and st[4]==st[5] for st in states),'peak':maxstates}

def predicate(delta,ql,qr,vl,vr,guard):
    left=2 if guard and ql==vl else ql
    right=delta[2] if guard and delta[qr]==vr else delta[qr]
    return left==right

def predicate_check(n):
    count=0; create=erase=0; witness={}
    for delta in itertools.permutations(range(n)):
      for ql,qr,vl,vr in itertools.product(range(2),range(2),range(-1,n),range(-1,n)):
        # Explicit physical temporary swaps, with D identity and E=delta.
        d=list(range(n)); e=list(delta)
        if vl>=0 and d[ql]==vl: d[ql],d[2]=d[2],d[ql]
        if vr>=0 and e[qr]==vr: e[qr],e[2]=e[2],e[qr]
        physical=d[ql]==e[qr]; predicted=predicate(delta,ql,qr,vl,vr,True)
        if physical!=predicted: raise AssertionError((n,delta,ql,qr,vl,vr))
        raw=ql==delta[qr]
        if physical and not raw: create+=1; witness.setdefault('created',[delta,ql,qr,vl,vr])
        if raw and not physical: erase+=1; witness.setdefault('erased',[delta,ql,qr,vl,vr])
        count+=1
    return {'n':n,'cases':count,'mismatches':0,'created':create,'erased':erase,'witness':witness}

def boundary(n,i):
    # Fixed binary selector; independent of outcomes. Delta is identity or swap(0,2).
    d=list(range(n)); e=list(range(n));
    if i&1: e[0],e[2]=e[2],e[0]
    hl=(0,0,0); hr=(0,1,0) if i&2 else hl
    ll=0 if i&4 else -1; lr=(2 if i&8 else 0) if i&4 else (-1 if not i&8 else 1)
    return (tuple(d),tuple(e),hl,hr,ll,lr)

def boundary_check(n):
    out=[]; us=actions(n,3)
    for i in range(16):
      init=boundary(n,i)
      for kind in READERS:
       for guard in (False,True):
        counts=[]
        for step,start in ((pull_step,init),(loc_step,as_loc(init))):
          states={start:1}
          for t in range(13):
            nxt=collections.defaultdict(int)
            for st,w in states.items():
              for bit in (0,1):
                ns,eq=step(st,bit,bit,kind,guard,us)
                if eq: nxt[ns]+=w
            states=dict(nxt)
          counts.append(sum(states.values()))
        brute=0
        for word in itertools.product((0,1),repeat=13):
          st=init
          for bit in word:
            st,eq=pull_step(st,bit,bit,kind,guard,us)
            if not eq: break
          else: brute+=1
        if len(set(counts+[brute]))!=1: raise AssertionError((n,i,kind,guard,counts,brute))
        out.append([i,kind,int(guard),brute])
    return out

def brute8():
    rows=[]
    for n,pair,kind,law,guard in [(3,2,'K0','common',0),(4,3,'LF3','eight',1),(5,2,'LF4','two',1)]:
      # Disjoint length-eight source mismatch schedules explicitly placed here.
      diffs={'common':set(),'eight':{1,2,5,6},'two':{2,6}}[law]
      us=actions(n,pair); masks=collections.Counter(); locmasks=collections.Counter()
      for word in itertools.product((0,1),repeat=8):
        st=initial(n); sl=initial(n); mask=[]; mask2=[]
        for t,bit in enumerate(word,1):
          b=bit^(t in diffs); st,e=pull_step(st,bit,b,kind,guard,us); sl,f=loc_step(sl,bit,b,kind,guard,us); mask.append(int(e)); mask2.append(int(f))
          if as_loc(st)!=sl or e!=f: raise AssertionError('brute machine mismatch')
        masks[tuple(mask)]+=1; locmasks[tuple(mask2)]+=1
      # DP by arbitrary mask with the same explicitly placed source schedule.
      for mask,w in masks.items():
        states={initial(n):1}
        for t,z in enumerate(mask,1):
          nxt=collections.defaultdict(int)
          for st,v in states.items():
            for bit in (0,1):
              ns,eq=pull_step(st,bit,bit^(t in diffs),kind,guard,us)
              if eq==bool(z): nxt[ns]+=v
          states=dict(nxt)
        if sum(states.values())!=w: raise AssertionError('brute aggregation')
      rows.append({'fixture':[n,pair,kind,law,guard],'words':256,'distinct_masks':len(masks),'mass':sum(masks.values())})
    return rows

def support_check():
    count=0
    for n in range(4,8):
      universe=set(range(n))
      for m in range(n+1):
       path=set(range(m))
       for s in range(n+1):
        subsets=list(itertools.combinations(universe,s)); observed=sum(not(path&set(x)) for x in subsets)
        expected=math.comb(n-m,s) if s<=n-m else 0
        assert observed==expected; count+=1
    return {'cells':count,'rule':'C(N-m,s)/C(N,s), including arbitrary subsets; singleton support cannot be a permutation support'}

def refs():
    rows=[]
    for s in range(84):
      a=Fraction(83-s,83)**13
      b=Fraction(math.comb(70,s),math.comb(83,s)) if s<=70 else Fraction(0)
      c=Fraction(s,83)**8*Fraction(83-s,83)**17
      rows.append({'s':s,'iid13':[a.numerator,a.denominator],'distinct13':[b.numerator,b.denominator],'mask_ref':[c.numerator,c.denominator]})
    return rows

def save(name,obj): (OUT/name).write_text(json.dumps(obj,sort_keys=True,indent=2)+'\n')
def compare(a,b):
    # Representations have different keys but identical aggregate scientific fields.
    fields=('status','numerator','denominator','nonidentity_mass','complete_state_mass','terminal_support','nonidentity_support','complete_state_support','peak')
    return all(a.get(k)==b.get(k) for k in fields)

def main():
    stage=sys.argv[1]
    if stage=='pilot':
      start=time.monotonic(); checks=brute8()
      tests=[]
      for n,pair,kind,law in [(3,2,'K0','common'),(5,3,'LF4','two')]:
       for guard in (False,True):
        x=census(n,pair,kind,law,guard,pull_step); y=census(n,pair,kind,law,guard,loc_step)
        assert compare(x,y) and x['status']=='PASS'; tests.append([n,pair,kind,law,guard,x])
      dur=time.monotonic()-start
      # Scientific field mutations tested without reliance on a hash.
      base=tests[-1][-1]; mutations={}
      for field in ('numerator','denominator','nonidentity_mass','complete_state_mass'):
        changed=dict(base); changed[field]+=1; mutations[field]=not compare(base,changed)
      assert all(mutations.values())
      data={'brute':checks,'tests':tests,'scientific_mutations_detected':mutations,'seconds':dur,'forecast_note':'Pilot cost alone does not establish full-grid and independent clean validation cost.'}
      save('pilot.json',data); print(json.dumps(data))
    elif stage=='main':
      rows=[]; begin=time.monotonic()
      for n,pair,kind,law,guard in itertools.product(range(4,8),range(4),READERS,LAWS,(False,True)):
        x=census(n,pair,kind,law,guard,pull_step); y=census(n,pair,kind,law,guard,loc_step)
        rows.append({'n':n,'pair':pair,'reader':kind,'law':law,'guard':guard,'physical':x,'inverse':y,'agreement':compare(x,y)})
      save('grid.json',rows); print('grid',len(rows),'seconds',time.monotonic()-begin,flush=True)
      preds=[predicate_check(n) for n in range(4,8)]; save('predicate.json',preds); print('predicate complete',flush=True)
      bounds={str(n):boundary_check(n) for n in range(4,8)}; save('boundary.json',bounds); print('boundary complete',flush=True)
      save('support.json',support_check()); save('reference.json',refs()); save('brute.json',brute8())
    else: raise ValueError(stage)
if __name__=='__main__': main()
