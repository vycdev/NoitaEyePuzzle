"""Fresh independent census controls, forecast and frozen one-shot audit replays."""
from efrt959_common import *
from efrt959_frame import LENGTHS,PACKET_SHA
import ctypes as C,random,math
IDS=['C1','G1','BW'];DOMAINS=[89308332,850750,4253750]
def chart(y,g):
    a,b,c=g//25,g//5%5,g%5
    while True:
        y=25*((y//25+a)%5)+5*((y//5%5+b)%5)+(y%5+c)%5
        if y<83:return y
def encode(model,key,plaintext):
    out=[]
    for b,row in enumerate(plaintext):
        got=[]
        if model=='C1':
            u,v,r,m,h=key;p=82
            for a in row:
                z=u*a+v+r;d=z%27;p=(p+1+d)%83;r=z//27;got.append((m*p+h)%83)
        else:
            m,q,g=key;phase=g%5 if model=='BW'else 0;g=g//5 if model=='BW'else g;x=0
            for t,a in enumerate(row):
                rate=1+(phase+b)%5 if model=='BW'and t>=24 else 1
                x=(x+rate*(a+1))%83;got.append(chart((m*x+q)%83,g))
        out.append(got)
    return out
def decode(model,key,cipher):
    out=[]
    for b,row in enumerate(cipher):
        got=[]
        if model=='C1':
            u,v,r,m,h=key;p=82;im=pow(m,-1,83);iu=pow(u,-1,27)
            for y in row:
                x=(y-h)*im%83;z=(x-p)%83
                if not 1<=z<=27:return None
                a=iu*(z-1-v-r)%27;r=(u*a+v+r)//27;p=x;got.append(a)
        else:
            m,q,g=key;phase=g%5 if model=='BW'else 0;g=g//5 if model=='BW'else g
            inv={chart(y,g):y for y in range(83)};p=q
            for t,y in enumerate(row):
                x=inv[y];rate=1+(phase+b)%5 if model=='BW'and t>=24 else 1
                z=(x-p)*pow(m*rate%83,-1,83)%83
                if not 1<=z<=27:return None
                got.append(z-1);p=x
        out.append(got)
    return out
def solve(model,cipher,name):
    clock('replay_call_before',model=model,name=name);t=time.monotonic();cap=1000000
    keys=(C.c_int*(cap*5))();depth=(C.c_int*9)();hist=(C.c_uint64*(9*137))();visited=C.c_uint64();slopes=(C.c_int*82)()
    lib=C.CDLL(str(G/'replay959.dylib'));lib.census959.argtypes=[C.c_int,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p,C.c_void_p,C.c_void_p,C.c_void_p];lib.census959.restype=C.c_longlong
    flat=sum(cipher,[]);n=lib.census959(IDS.index(model),(C.c_int*1027)(*flat),keys,cap,depth,hist,C.byref(visited),slopes)
    secs=time.monotonic()-t;charge('replay_'+name,secs)
    assert n<=cap,'REPLAY_OUTPUT_CAP';assert visited.value==DOMAINS[IDS.index(model)]
    for b in range(9):assert sum(hist[b*137+t]for t in range(137))==visited.value
    raw=bytes(keys)[:n*5*4];p=G/'replays'/f'{name}.keys.i32';p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
    result=dict(model=model,legal=n,domain=visited.value,seconds=secs,body_max_depths=list(depth),key_width=5,keys_path=str(p.relative_to(ROOT)),keys_sha256=sha(p),histogram=[[int(hist[b*137+t])for t in range(LENGTHS[b]+1)]for b in range(9)])
    if model=='C1':result['slope_violations']=list(slopes)
    write(G/'replays'/f'{name}.json',result);return result
def controls():
    clock('stage3_controls_before');t=time.monotonic()
    subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/efrt959_replay.cpp'),'-o',str(G/'replay959.dylib')],check=True)
    charge('replay_compile',time.monotonic()-t);rows=[]
    for j,m in enumerate(IDS):
        for i in range(2):
            rng=random.Random(959300000+100*j+i);pt=[[rng.randrange(27)for _ in range(n)]for n in LENGTHS]
            key=[rng.choice([u for u in range(1,27)if math.gcd(u,27)==1]),rng.randrange(27),rng.randrange(27),rng.randrange(1,83),rng.randrange(83)]if m=='C1'else[rng.randrange(1,83),rng.randrange(83),rng.randrange(625 if m=='BW'else 125)]
            ct=encode(m,key,pt);assert decode(m,key,ct)==pt
            name=f'CONTROL_{m}_{i}';z=solve(m,ct,name);raw=(ROOT/z['keys_path']).read_bytes()
            import array
            a=array.array('i');a.frombytes(raw);width=5 if m=='C1'else 3
            located=any(list(a[k:k+width])==key for k in range(0,len(a),5));assert located,('PLANTED_KEY_DROPPED',m,i)
            assert encode(m,key,decode(m,key,ct))==ct
            rows.append(dict(model=m,case=i,key=key,planted_exact_text_in_returned_legal_set=located,physical_roundtrip=True,seconds=z['seconds'],legal=z['legal'],not_a_recovery_gate=True))
    forecast={m:dict(two_controls_passed=True,maximum_seconds=max(x['seconds']for x in rows if x['model']==m),forecast_seconds=max(x['seconds']for x in rows if x['model']==m)*2,admitted=max(x['seconds']for x in rows if x['model']==m)*2<=1200)for m in IDS}
    write(R/'REPLAY_CONTROLS.json',dict(rows=rows,forecast=forecast,meaning='Exact planted key and full text recovered within the complete unranked legal set. These are mechanical positive controls, not selected-plaintext or owner-gate credit.'))
    clock('stage3_controls_checkpoint');print(json.dumps(forecast))
def eye():
    clock('stage3_replay_before');pushed(R/'REPLAY959.md')
    fr=read(R/'REPLAY_FREEZE.json')
    for p,h in fr['pins'].items():assert sha(ROOT/p)==h,('REPLAY_PIN',p)
    assert not(R/'REPLAY_ACCESS_STARTED.json').exists(),'NO_REPLAY_RERUN'
    write(R/'REPLAY_ACCESS_STARTED.json',dict(utc=utc(),single_run_each=True))
    assert sha(G/'EYE_INPUT.json')==PACKET_SHA;ct=read(G/'EYE_INPUT.json')['ciphertext'];rows=[]
    expected={'G1':[8,8,8,10,8,13,8,8,8],'BW':[8,8,8,10,8,13,8,8,8]}
    for m in IDS:
        if not fr['forecasts'][m]['admitted']:
            rows.append(dict(model=m,label='REPLAY_TOO_BIG'));continue
        z=solve(m,ct,'EYE_REPLAY_'+m)
        agrees=z['legal']==0 and(m not in expected or z['body_max_depths']==expected[m])
        row=dict(model=m,label='REPLAY_AGREES'if agrees else'REPLAY_DISAGREES',**z)
        if z['legal']:
            import array
            a=array.array('i');a.frombytes((ROOT/z['keys_path']).read_bytes());texts=[]
            for k in range(0,len(a),5):
                key=list(a[k:k+(5 if m=='C1'else 3)]);pt=decode(m,key,ct);assert pt is not None and encode(m,key,pt)==ct
                texts.append(dict(key=key,text=[''.join('abcdefghijklmnopqrstuvwxyz '[v]for v in b)for b in pt]))
            write(R/'REPLAY_CANDIDATES.json',texts);row['stop']='HOLD_EYE_CANDIDATE';rows.append(row);break
        if m=='C1':
            old=read(ROOT/'results/c1k1_eye_run_20261102/EYE_RESULT.json')['predictions']['C1']['slopes']
            row['all82_slope_counts_match']=z['slope_violations']==[v['violations']for v in old]
            if not row['all82_slope_counts_match']:row['label']='REPLAY_DISAGREES'
        rows.append(row);write(R/'REPLAY_RESULTS.json',dict(rows=rows))
        if row['label']=='REPLAY_DISAGREES':break
    write(R/'REPLAY_RESULTS.json',dict(rows=rows));clock('stage3_replay_checkpoint',labels=[x['label']for x in rows]);print([(x['model'],x['label'],x.get('legal'),x.get('body_max_depths'))for x in rows])
if __name__=='__main__':
    import sys
    globals()[sys.argv[1]]()
