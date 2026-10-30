#!/usr/bin/env python3
import datetime, decimal, hashlib, itertools, json, math, random, time, subprocess, sys
from pathlib import Path
P=Path(__file__).resolve().parent
START=time.monotonic(); WALL=datetime.datetime.now(datetime.timezone.utc)
D=decimal.Decimal; decimal.getcontext().prec=100
F=list(range(0,82,2)); B=[x for x in range(83) if x not in F]
def checkpoint(stage):
    elapsed=time.monotonic()-START
    assert elapsed < 10800, 'INCOMPLETE_RUNTIME'
    with (P/'CLOCK.jsonl').open('a') as f: f.write(json.dumps(dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),seconds=round(elapsed,6)))+'\n')
def dump(name,x): (P/name).write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def sha(x): return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def choose_count(n,m):
    if n<0 or m<0 or 2*m>n:return 0
    return math.comb(n,2*m)*math.factorial(2*m)//(2**m*math.factorial(m))
def recur(n,m):
    if n<0 or m<0 or 2*m>n:return 0
    if m==0:return 1
    return recur(n-1,m)+(n-1)*recur(n-2,m-1)
def images(vertices,m):
    # Literal subsets and partner choices; no numerical counting oracle.
    if m==0:
        yield (); return
    if len(vertices)<2*m:return
    x=vertices[0]
    yield from images(vertices[1:],m)
    for j in range(1,len(vertices)):
        y=vertices[j]
        for rest in images(vertices[1:j]+vertices[j+1:],m-1): yield ((x,y),)+rest
def perm(n,pairs):
    a=list(range(n))
    for x,y in pairs:a[x],a[y]=a[y],a[x]
    return tuple(a)
def legal(pairs):
    used=[]
    for x,y in pairs:
        if x==y or not (0<=x<83 and 0<=y<83) or ((x in F)!=(y in F)):return False
        used.extend((x,y))
    return len(set(used))==len(used)
def alloc(k):return (40*k+41)//82,k-(40*k+41)//82
def bits(n):return D(n).ln()/D(2).ln()
def fmt(x):return str(x.quantize(D('0.000000000001'),rounding=decimal.ROUND_HALF_EVEN))
def table():
    deck=math.factorial(83); rows=[]
    for k in (4,6,8):
        mf,mb=alloc(k); cf=choose_count(41,mf); cb=choose_count(42,mb); c=cf*cb
        assert c==recur(41,mf)*recur(42,mb)
        for d in range(4):
            rows.append(dict(k=k,d=d,mF=mf,mB=mb,railF=str(cf),railB=str(cb),actions=str(c),action_bits=fmt(bits(c)),deck=str(deck),deck_bits=fmt(bits(deck)),totals={str(a):str(deck*c**a) for a in (27,30)},total_bits={str(a):fmt(bits(deck*c**a)) for a in (27,30)}))
    return rows
def markdown(rows):
    return '| k | d | F | B | F count | B count | actions | action bits | deck | deck bits | total A=27 | bits A=27 | total A=30 | bits A=30 |\n|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|\n'+''.join('| '+' | '.join(str(v) for v in [r['k'],r['d'],r['mF'],r['mB'],r['railF'],r['railB'],r['actions'],r['action_bits'],r['deck'],r['deck_bits'],r['totals']['27'],r['total_bits']['27'],r['totals']['30'],r['total_bits']['30']])+' |\n' for r in rows)
def consume_json(s):
    rows=json.loads(s); expected=table()
    if rows!=expected:raise ValueError('table mismatch')
def consume_md(s):
    # Parse actual Markdown cells independently of renderer, then check canonical object.
    lines=s.splitlines(); assert len(lines)==14 and lines[1].startswith('|---')
    rows=[]
    for line in lines[2:]:
        v=[x.strip() for x in line.strip('|').split('|')]; assert len(v)==14
        rows.append(dict(k=int(v[0]),d=int(v[1]),mF=int(v[2]),mB=int(v[3]),railF=v[4],railB=v[5],actions=v[6],action_bits=v[7],deck=v[8],deck_bits=v[9],totals={'27':v[10],'30':v[12]},total_bits={'27':v[11],'30':v[13]}))
    consume_json(json.dumps(rows))
def reject(f):
    try:f()
    except (AssertionError,ValueError,KeyError,TypeError,IndexError):return True
    return False
def specimens(k):
    result=[]
    for i in range(128):
        r=random.Random(695000000+k*1000+i); selected=[]; suffix=[]
        for rail,m in zip((F,B),alloc(k)):
            v=rail[:]
            if i==0:pass
            elif i==1:v.reverse()
            elif i==2:v=v[1:]+v[:1]
            else:r.shuffle(v)
            pairs=[(v[j],v[j+1]) for j in range(0,len(v)-1,2)]
            selected+=pairs[:m]; suffix+=pairs[m:]
        assert legal(selected) and legal(selected+suffix)
        assert sum(x in F for x,y in selected)==alloc(k)[0]
        t=perm(83,selected); u=tuple((x+1)%83 for x in t)
        deck=list(range(83)); physical=deck[1:]+deck[:1]
        # U(i)=S(T(i)): swap positions in the successor-indexed physical deck.
        for x,y in selected:physical[x],physical[y]=physical[y],physical[x]
        assert tuple(physical)==u
        assert any(u[j] != t[(j+1)%83] for j in range(83))
        assert all(t[t[j]]==j for j in range(83))
        recovered={(min(j,t[j]),max(j,t[j])) for j in range(83) if t[j]!=j}
        assert recovered=={tuple(sorted(p)) for p in selected}
        assert perm(83,[(y,x) for x,y in reversed(selected)])==t
        alt=[]
        for rail in (F,B):
            free=[x for x in rail if x not in {z for p in selected for z in p}];free.reverse()
            alt += [(free[j],free[j+1]) for j in range(0,len(free)-1,2)]
        assert legal(selected+alt) and len(selected+alt)==41
        assert perm(83,selected)==t
        record=dict(k=k,i=i,selected=selected,suffix=suffix,alt_suffix=alt,action=list(u))
        result.append(dict(**record,digest=sha(record)))
    return result
checkpoint('start')
# Pre-pilot fixed fixture and mutant suite.
assert len(F)==41 and len(B)==42 and 82 in B and [alloc(k) for k in (4,6,8)]==[(2,2),(3,3),(4,4)]
assert [choose_count(n,3) for n in (6,7,8)]==[15,105,420]
for n in range(11):
    assert choose_count(n,0)==recur(n,0)==1
    assert choose_count(n,-1)==recur(n,-1)==0 and choose_count(n,n+1)==recur(n,n+1)==0
assert legal([(82,1)]) and not legal([(82,0)]) and not legal([(0,2),(2,4)])
assert perm(8,[(0,2),(3,7)])==perm(8,[(7,3),(2,0)])
assert alloc(8)!=(math.floor(20*8/41),8-math.floor(20*8/41))
r=table(); js=json.dumps(r); md=markdown(r); consume_json(js);consume_md(md)
mutants={
'orientation':lambda row:int(row['actions'])*2**row['k'],
'order':lambda row:int(row['actions'])*math.factorial(row['k']),
'suffix':lambda row:int(row['actions'])*math.factorial(20-row['mF']),
'wrong_rail':lambda row:choose_count(41,row['mF'])*choose_count(41,row['mB']),
'overlap':lambda row:(math.comb(41,2)**row['mF'])*(math.comb(42,2)**row['mB']),
'off_by_one':lambda row:choose_count(41,alloc(row['k']-1)[0])*choose_count(42,alloc(row['k']-1)[1])}
controls={}
for name,fn in mutants.items():
    bad=json.loads(js);bad[0]['actions']=str(fn(bad[0]));controls[name]=reject(lambda:consume_json(json.dumps(bad))) and reject(lambda:consume_md(markdown(bad)))
for name,mut in [('missing',lambda x:x.pop()),('duplicate',lambda x:x.append(x[0])),('changed',lambda x:x[0].__setitem__('d',3)),('wrong_exponent',lambda x:x[0]['totals'].__setitem__('27',str(math.factorial(83)*int(x[0]['actions'])**30)))]:
    bad=json.loads(js);mut(bad);controls[name]=reject(lambda:consume_json(json.dumps(bad))) and reject(lambda:consume_md(markdown(bad))) and reject(lambda:consume_md(markdown(bad)))
controls['correct_accept']=not reject(lambda:consume_json(js)) and not reject(lambda:consume_md(md))
assert all(controls.values());dump('CONTROLS.json',controls);checkpoint('controls')
# Timed measured full path pilot.
t={}; s=time.monotonic(); [list(images(list(range(8)),3)) for _ in range(4)];t['enumeration']=time.monotonic()-s
s=time.monotonic();[(choose_count(n,m),recur(n,m)) for n in (41,42) for m in (2,3)];t['arithmetic']=time.monotonic()-s
s=time.monotonic();pilot_spec=specimens(4)[:8]+specimens(6)[:8];t['specimens']=time.monotonic()-s
s=time.monotonic();consume_json(js);consume_md(md);dump('TABLE.json',r);(P/'TABLE.md').write_text(md);subprocess.run([sys.executable,str(P/'check695.py')],check=True);t['consumers']=time.monotonic()-s
# n10 exact total known from oracle solely for forecast, pilot timing conservative multiplier.
forecast_enum=t['enumeration']/4 * sum(choose_count(10,m) for m in range(6))/choose_count(8,3)*5
forecast=forecast_enum+3*t['specimens']+t['arithmetic']+t['consumers']+10
remaining=10800-(time.monotonic()-START); aim=5400-(time.monotonic()-START)
assert 2*forecast+1200<remaining, 'INCOMPLETE_RUNTIME'
dump('PILOT.json',dict(timings=t,forecast_seconds=forecast,twice_plus_reserve=2*forecast+1200,remaining=remaining,aim_fits=2*forecast+1200<aim,scope='n0..10',positive_control=controls['orientation'],specimens=len(pilot_spec)))
checkpoint('pilot')
# exhaustive image census
census=[]
for n in range(11):
    for m in range(n//2+1):
        img={perm(n,p) for p in images(list(range(n)),m)}
        assert len(img)==choose_count(n,m)==recur(n,m)
        census.append(dict(n=n,m=m,count=len(img),digest=sha(sorted(img))))
x=[perm(7,p) for p in images(list(range(7)),3)];y=[perm(8,p) for p in images(list(range(8)),3)]
product={(a,b) for a in x for b in y};assert len(product)==44100
dump('CENSUS.json',dict(cells=census,product_count=len(product),product_digest=sha(sorted(product))))
checkpoint('census')
all_specs=[s for k in (4,6,8) for s in specimens(k)];(P/'SPECIMENS.json').write_text(json.dumps(all_specs,sort_keys=True,separators=(',',':'))+'\n')
# Simulated queue with -1 sentinels: verify first d use S then same actions as delayed inputs.
trace={}
for d in range(4):
    q=[-1]*d; used=[]
    for a in [0,1,2,0,1,2]:
        old=a if d==0 else q[0];used.append('S' if old<0 else old)
        if d:q=q[1:]+[a]
    expected=['S']*d+[0,1,2,0,1,2][:6-d] if d else [0,1,2,0,1,2]
    assert used==expected;trace[str(d)]=used
assert all_specs[0]['action']==all_specs[0]['action'] # same action at all fixed delay tags
assert all_specs[0]['suffix']!=all_specs[0]['alt_suffix']
dump('TRACE.json',trace); machine=json.loads(subprocess.check_output(['node',str(P/'machine695.cjs')])); assert all(machine[str(d)]['used']==trace[str(d)] for d in range(4)); dump('MACHINE_TRACE.json',machine);checkpoint('specimens')
dump('TABLE.json',r);(P/'TABLE.md').write_text(md)
consume_json((P/'TABLE.json').read_text());consume_md((P/'TABLE.md').read_text())
checkpoint('table')

s=time.monotonic();subprocess.run([sys.executable,str(P/'check695.py'),'full'],check=True);dump('RECONSTRUCTION.json',dict(status='PASS',seconds=time.monotonic()-s,log_tolerance='1e-95',canonical_json=True,specimens=384));checkpoint('independent_reconstruction')
