"""Step213 constructive fixed-law pilot. One serial worker, no producer imports.

Two prescribed source laws over the empirical saved121 source library. Fresh
TC/Q4 keys use the published distribution after fixing the free site naming.
No key/source rejection on scores; only original universal no-double legality.
"""
import study as T
from study import *
import subprocess
import card213 as C

LAWS=('single_fork','two_four_substitutions')

def rng(*tags):
    return random.Random(int.from_bytes(hashlib.sha256(json.dumps([213000000,*tags],separators=(',',':')).encode()).digest(),'big'))

def shuffled(seq,r):
    a=list(seq);r.shuffle(a);return a

def key(trial,A):
    # Coordinate gauge: read[a]=a, F=0..40. Its random conjugate has exactly
    # the same physical outputs. A uniform initial deck includes the random
    # favourites and their assignments without redundant latent sampling.
    r=rng('TC-key',trial);F=list(range(41));N=list(range(41,83));readers=list(range(A));S=list(range(83))
    for reg in (F,N):
        v=shuffled(reg,r)
        for p,x in zip(reg,v):S[p]=x
    xf=shuffled(F,r);xn=shuffled(N,r)
    for x,y in zip(xf,xn):
        if r.random()<.015673386:S[x],S[y]=S[y],S[x]
    U=[];attempts=[]
    for a in range(A):
        for attempt in range(1,10001):
            P=list(range(83))
            for _ in range(16):
                x=r.randrange(83);cross=r.random()<.015673386
                region=(N if cross else F) if x<41 else (F if cross else N)
                y=r.choice([v for v in region if v!=x]);P[x],P[y]=P[y],P[x]
            u=[S[p] for p in P]
            if all(u[p]!=a for p in readers):break
        else:raise RuntimeError('TC universal legality cap')
        U.append(u);attempts.append(attempt)
    return dict(id='TB3',deck=shuffled(range(83),r),read=readers,actions=U,S=S,regionF=F,regionN=N,attempts=attempts,m=16,c=.015673386)

def qkey(base,trial):
    r=rng('Q4-key',trial);F=base['regionF'];N=base['regionN'];readers=base['read'];Q=shuffled([p for p in F if p not in readers],r)[:4]
    active=[p for p in F if p not in Q];S=list(range(83))
    for reg in (active,N):
        v=shuffled(reg,r)
        for p,x in zip(reg,v):S[p]=x
    xf=shuffled(active,r);xn=shuffled(N,r)
    for x,y in zip(xf,xn):
        if r.random()<.015673386:S[x],S[y]=S[y],S[x]
    U=T.q4_actions(83,readers,Q,tuple(S))
    return dict(id='Q4',deck=base['deck'],read=readers,actions=U,S=S,regionF=F,regionN=N,quarantine=Q)

def keyshuffle(k,trial):
    pi=shuffled(range(len(k['read'])),rng('joint-alphabet-shuffle',trial))
    return dict(k,read=[k['read'][a] for a in pi],actions=[k['actions'][a] for a in pi],shuffle_pi=pi)

def source(q,law):
    pt=[w[:] for w in q['pt']];A=len(q['key']['read']);stop=min(len(pt[0]),len(pt[1]))
    assert lcp(pt[0],pt[1])==24
    pt[1][25:stop]=pt[0][25:stop]
    if law=='two_four_substitutions':
        # Retain original tick24 to preserve the three-way header fork.
        for t in list(range(25,28))+list(range(32,36)):pt[1][t]=(pt[0][t]+1)%A
        assert all(pt[0][t]!=pt[1][t] for t in list(range(24,28))+list(range(32,36)))
        assert pt[0][28:32]==pt[1][28:32]
    assert [lcp(a,b) for a,b in it.combinations(pt,2)]==[lcp(a,b) for a,b in it.combinations(q['pt'],2)]
    return pt

def physical_decode(k,outputs):
    # Separate label->site scatter representation, no gather forward reuse.
    pos=list(inv(k['deck']));ui=[inv(u) for u in k['actions']];out=[]
    for c in outputs:
        a=k['read'].index(pos[c]);out.append(a);pos=[ui[a][p] for p in pos]
    return out

def block_witnesses(q):
    # Exact all-offset shared source spans >=8: ensure one partial bijection.
    count=0
    for i,j in it.combinations(range(9),2):
        a=q['pt'][i];b=q['pt'][j];starts=collections.defaultdict(list)
        for v in range(len(b)-7):starts[tuple(b[v:v+8])].append(v)
        for u in range(len(a)-7):
            for v in starts.get(tuple(a[u:u+8]),[]):
                if u and v and a[u-1]==b[v-1]:continue
                size=8
                while u+size<len(a) and v+size<len(b) and a[u+size]==b[v+size]:size+=1
                f={};g={}
                for x,y in zip(q['S'][i][u:u+size],q['S'][j][v:v+size]):
                    assert x not in f or f[x]==y
                    assert y not in g or g[y]==x
                    f[x]=y;g[y]=x
                count+=1
    return count

def packet(q,law,k,control,trial):
    pt=source(q,law);k=keyshuffle(k,trial) if control else k
    for a,u in enumerate(k['actions']):
        assert sorted(u)==list(range(83)) and all(u[p]!=k['read'][a] for p in k['read'])
    tr=[trace(k,w) for w in pt];S=[t['out'] for t in tr]
    assert all(not any(t['guards']) for t in tr)
    assert [physical_decode(k,w) for w in S]==pt
    assert all(x!=y for s in S for x,y in zip(s,s[1:]))
    assert [lcp(a,b) for a,b in it.combinations(S,2)]==[lcp(a,b) for a,b in it.combinations(pt,2)]
    return dict(uid=f'{law}|{k["id"]}|{int(control)}|{trial}',law=law,id=k['id'],control=control,trial=trial,source_trial=q['trial'],language=q['language'],book=q['book'],pt=pt,S=S,key=k)

def detect_packets(name,qs):
    src=GEN/(name+'_detector_inputs.jsonl');dst=GEN/(name+'_detector_outputs.jsonl')
    with src.open('w') as f:
        for q in qs:f.write(json.dumps(dict(uid=q['uid'],S=q['S']))+'\n')
    env=os.environ.copy();env['UV_THREADPOOL_SIZE']='1'
    subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'detector213.cjs'),str(src),str(dst)],env=env,check=True)
    return {q['uid']:q['H'] for q in map(json.loads,dst.open())}

def score(q,H):
    s=dict(uid=q['uid'],law=q['law'],id=q['id'],control=q['control'],trial=q['trial'],source_trial=q['source_trial'],language=q['language'])
    s.update(C.scalar_count(q['S'],H));s.update(C.structure_count(q['S'],H));s.update(C.lag_count(q['S']))
    rr=[];masks=0
    for i,j in it.combinations(range(9),2):
        d=lcp(q['S'][i],q['S'][j])
        if not 0<d<min(len(q['S'][i]),len(q['S'][j])):continue
        rr.extend(e-b for b,e in runs(q['S'][i],q['S'][j],d))
        if fullmask(q['S'][i],q['S'][j],d):masks+=1
    s['run13']=any(v>=13 for v in rr);s['Lmax']=max(rr,default=0);s['mask_count']=masks;s['mask_any']=masks>0
    s['E1W1_mask']=fullmask(q['S'][0],q['S'][1],24)
    s['block_witnesses']=block_witnesses(q)
    # Independent regex implementation of every run and separate S2/E8 totals.
    import re
    lens=[];count32=count8=0
    for i,j in it.combinations(range(9),2):
        x=q['S'][i];y=q['S'][j];d=lcp(x,y)
        if not 0<d<min(len(x),len(y)):continue
        bits=''.join(str(int(a==b)) for a,b in zip(x[d+1:d+65],y[d+1:d+65]))
        lens.extend(len(m[0]) for m in re.finditer('1+',bits));count32+=bits[:32].count('1');count8+=bits[:8].count('1')
    assert s['Lmax']==max(lens,default=0) and s['S2']==count32 and s['E8']==(count8/count32 if count32 else None)
    return s

def summary(scores):
    out=[]
    for law in LAWS:
        for id_ in ('Q4','TB3'):
            for control in (False,True):
                rows=[s for s in scores if s['law']==law and s['id']==id_ and s['control']==control]
                if not rows:continue
                def dist(k):
                    xs=sorted(s[k] for s in rows if s[k] is not None);n=len(xs)
                    return dict(n=n,median=statistics.median(xs) if n else None,central95=[xs[max(1,math.ceil(.025*n))-1],xs[math.ceil(.975*n)-1]] if n else [None,None])
                out.append(dict(law=law,id=id_,control=control,n=len(rows),run13=sum(s['run13'] for s in rows),mask_any=sum(s['mask_any'] for s in rows),mask_windows=sum(s['mask_count'] for s in rows),E1W1_mask=sum(s['E1W1_mask'] for s in rows),structure_hits={k:sum(s['hits'][k] for s in rows) for k in C.FLOORS},b=dist('b'),S2=dist('S2'),E8=dist('E8'),Lmax=dist('Lmax'),doubles=sum(s['doubles'] for s in rows),unknown_closures=sum(s['closure_status']=='UNKNOWN' for s in rows)))
    return out

def select(scores):
    tests=[]
    for law in LAWS:
        rows={s['trial']:s for s in scores if s['law']==law and s['id']=='Q4' and not s['control']}
        refs={s['trial']:s for s in scores if s['law']==law and s['id']=='TB3' and not s['control']}
        wins=sum(s['run13'] and not refs[t]['run13'] for t,s in rows.items());losses=sum(not s['run13'] and refs[t]['run13'] for t,s in rows.items())
        hits=[sum(s['hits'][k] for s in rows.values()) for k in C.FLOORS]
        tests.append(dict(law=law,wins=wins,losses=losses,**advance(wins,losses,hits,len(rows))))
    order=sorted(range(len(tests)),key=lambda i:tests[i]['p']);last=0
    for rank,i in enumerate(order):
        last=max(last,min(1,tests[i]['p']*(len(tests)-rank)));tests[i]['holm2_p']=last
        tests[i]['advance']=tests[i]['advance'] and last<.01
    return tests

def power():
    # Full-size legal Q4 positive: a single fork then 13 distinct shared tokens.
    positives=0
    for j in range(32):
        Q=[37,38,39,40];readers=list(range(27));U=q4_actions(83,readers,Q,tuple(range(83)))
        k=dict(deck=shuffled(range(83),rng('power-deck',j)),read=readers,actions=U,id='Q4')
        a=[20,21]*12+[0]+list(range(2,15));b=[20,21]*12+[1]+list(range(2,15))
        x=trace(k,a)['out'];y=trace(k,b)['out'];d=lcp(x,y)
        assert d==24 and max(e-s for s,e in runs(x,y,d))>=13
        assert physical_decode(k,x)==a and physical_decode(k,y)==b;positives+=1
    # Minimal detectable discordances is 8 after the two-law correction.
    assert 2*advance(7,0,[32]*6)['p']>=.01 and 2*advance(8,0,[32]*6)['p']<.01
    return dict(status='PASS',legal_fullsize_plants=32,detected=positives,n=32,one_test_floor=2**-32,holm2_first_floor=2**-31,minimum_all_positive_discordances=8,
        exact_power_if_TB3_zero={str(p):sum(math.comb(32,k)*p**k*(1-p)**(32-k) for k in range(8,33)) for p in (.1171875,.21628042194870853,.25,.5,1.)},
        qualification='Detector/decision capability on supplied legal plants, plus explicit effect-size power curve. Not guaranteed power under the untested natural-template mechanism.')

def render(result):
    lines=['# Constructive pilot receipt','',result['status'],'']
    for row in result.get('summaries',[]):lines.append(json.dumps(row,sort_keys=True))
    for row in result.get('tests',[]):lines.append(json.dumps(row,sort_keys=True))
    return '\n'.join(lines)+'\n'

def rehearse():
    clock('stage3_before_power_and_complete_rehearsal');T.rehearse()
    saved=list(packets(sources()[0]));seeds=[next(q for q in saved if q['language']==l) for l in ('en','fi')]
    qs=[]
    for j,q in enumerate(seeds):
        trial=213900000+j;base=key(trial,len(q['key']['read']));Q=qkey(base,trial)
        for law in LAWS:
            for k in (base,Q):
                for control in (False,True):qs.append(packet(q,law,k,control,trial))
    H=detect_packets('rehearsal',qs);ss=[score(q,H[q['uid']]) for q in qs]
    z=dict(status='REHEARSAL',summaries=summary(ss),tests=select(ss));assert len(z['summaries'])==8 and len(z['tests'])==2
    with (GEN/'rehearsal_packets.jsonl').open('w') as f:
        for q in qs:f.write(json.dumps(q)+'\n')
    with (GEN/'rehearsal_scores.jsonl').open('w') as f:
        for s in ss:f.write(json.dumps(s)+'\n')
    dump('PILOT_REHEARSAL_RESULT.json',z)
    for branch in ('REHEARSAL','STOP','ADVANCE','NOT_RUN power stop'):
        assert branch in render(dict(z,status=branch))
    (GEN/'rehearsal_report.md').write_text(render(z));dump('POWER.json',power())
    dump('PILOT_REHEARSAL.json',dict(status='PASS',packets=len(qs),scored=len(ss),block_witnesses=sum(s['block_witnesses'] for s in ss),roundtrip_characters=sum(sum(map(len,q['S'])) for q in qs),all_8_cells=True,all_2_laws=True,all_report_and_selection_branches=True,fixtures_have_no_pilot_credit=True))
    clock('stage3_power_and_complete_rehearsal_checkpoint_PASS')

def freeze():
    assert read(OUT/'PILOT_REHEARSAL.json')['status']=='PASS' and read(OUT/'POWER.json')['status']=='PASS'
    assert read(OUT/'DELIVERY_REHEARSAL.json')['status']=='PASS'
    assert read(OUT/'VALIDATION_REHEARSAL.json')['status']=='PASS'
    p=dict(task=213,utc=dt.datetime.now(dt.timezone.utc).isoformat(),namespace=213000000,n=32,laws=list(LAWS),seed_source=213000001,
        source='Sample16 English and16 Finnish original121 TB3 supplied plaintext packets without replacement, alternate languages. Empirical source library, not new natural corpus draws.',
        single_fork='Keep original E1/W1 differing token24; copy E1 tokens25..97 into W1. Other bodies and W1 final4 tokens unchanged.',
        two_four_substitutions='Same copy law; original W1 tick24 retained; W1 ticks25..27,32..35 = (E1 token+1) modulo A. Bridge28..31 and suffix36..97 shared. No score conditioning.',
        keys='Fresh TC-m16,c=.015673386 universally legal rejected actions and Q4 with four nonreader FIFO sites. Free site gauge fixed. Python Random/SHA streams, not a seed replay of historical JS.',
        controls='For each fixed-law candidate and its matched TC key, apply one common random alphabet permutation to read/action assignments. Same plaintext, all copied blocks preserved.',
        primary='Any of36 pairs has a maximal equality run>=13 within lags1..64 after positive prefix and first mismatch.',mask='At first mismatch of any pair:4 unequal,4equal,4unequal,13equal; fixed E1/W1 prefix24 also reported. No trailing inequality required.',
        test='Exact paired binary McNemar/sign one-sided candidate>TB3; conditional fair signs on discordances. Holm over the two source laws at p<.01.',
        advancement='Positive run-rate difference,Holm2 p<.01,each of six canonical structure items hits in>=4/32,and zero doubles. No further screen authorized by this task.',
        structure_thresholds=C.FLOORS,structure_order=list(C.FLOORS),source_replacements='None; any failure is recorded and stops the affected branch.',
        limits='Engineered source laws and empirical library. Matched controls are structure-preserving supplied-language diagnostics. No language discovery or Eye likelihood ratio.',
        files=[pin(OUT/f) for f in ('study.py','pilot.py','card213.py','detector213.cjs','theory.md','ACCESS.json','deliver.py','validate.py')])
    dump('PROTOCOL.json',p);(OUT/'PROTOCOL.sha256').write_text(pin(OUT/'PROTOCOL.json')['sha256']+'\n')
    clock('stage3_protocol_frozen_before_pilot_draws')

def run():
    clock('stage3_pilot_before');p=read(OUT/'PROTOCOL.json')
    assert pin(OUT/'PROTOCOL.json')['sha256']==(OUT/'PROTOCOL.sha256').read_text().strip()
    for z in p['files']:assert pin(z['path'])==z
    saved=list(packets(sources()[0]));r=random.Random(213000001)
    selected={l:r.sample(sorted([q for q in saved if q['language']==l],key=lambda q:q['trial']),16) for l in ('en','fi')}
    sources32=[q for pair in zip(selected['en'],selected['fi']) for q in pair];qs=[]
    dump('PILOT_SOURCE_SELECTION.json',[dict(trial=q['trial'],language=q['language'],source_sha256=hashlib.sha256(json.dumps(q['pt']).encode()).hexdigest()) for q in sources32])
    for j,q in enumerate(sources32):
        trial=213000000+j;base=key(trial,len(q['key']['read']));Q=qkey(base,trial)
        for law in LAWS:
            for k in (base,Q):
                for control in (False,True):qs.append(packet(q,law,k,control,trial))
    with (GEN/'pilot_packets.jsonl').open('x') as f:
        for q in qs:f.write(json.dumps(q)+'\n')
    H=detect_packets('pilot',qs);scores=[score(q,H[q['uid']]) for q in qs]
    with (GEN/'pilot_scores.jsonl').open('x') as f:
        for s in scores:f.write(json.dumps(s)+'\n')
    z=dict(status='COMPLETE',summaries=summary(scores),tests=select(scores),packets=len(qs),roundtrip_characters=sum(sum(map(len,q['S'])) for q in qs),block_witnesses=sum(s['block_witnesses'] for s in scores),unknown_closures=sum(s['closure_status']=='UNKNOWN' for s in scores))
    dump('PILOT.json',z);(GEN/'pilot_receipt.md').write_text(render(z))
    writecsv('PILOT_CASES.csv',[{k:s[k] for k in ('uid','law','id','control','trial','source_trial','language','b','S2','E8','Lmax','run13','mask_count','E1W1_mask','doubles','passages','extras','max_offsets','closures','closure_status','noncommuting','triangle_agreements','triangle_failures')} for s in scores])
    clock('stage3_pilot_checkpoint_COMPLETE')

if __name__=='__main__':globals()[sys.argv[1]]()
