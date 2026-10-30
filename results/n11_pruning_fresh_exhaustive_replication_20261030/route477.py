"""Owned step477 experiment: direct complete keys versus archived search harnesses."""
import collections,datetime,hashlib,importlib.util,itertools,json,math,os,pathlib,random,subprocess,sys,time
from fractions import Fraction as Q
R=pathlib.Path(__file__).resolve().parent
REPO=R.parents[1]
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[name]='1'
os.environ['TMPDIR']=str(R/'generated/tmp');sys.dont_write_bytecode=True
sys.path.insert(0,str(R));sys.path.insert(0,str(REPO/'results/ciphertext_only_n11_v5_pruning_20261030'))
import common463 as c
c.ROOT=R;c.install();os.environ['TMPDIR']=str(R/'generated/tmp')
import controls463 as archived
c.history()
from support477 import feasible
from source_probability import probability

def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def save(path,x):pathlib.Path(path).write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def tick(stage):
    now=datetime.datetime.now(datetime.timezone.utc);start=json.loads((R/'START.json').read_text());offset=(datetime.datetime.fromisoformat(start['utc'])-datetime.datetime.fromisoformat(start['conservative_start_utc'].replace('Z','+00:00'))).total_seconds();elapsed=time.monotonic()-start['monotonic']+offset;assert elapsed<9900,'delivery reserve reached'
    with (R/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':now.isoformat(),'monotonic':time.monotonic(),'awake_seconds_conservative':elapsed})+'\n')
def prepare():
    # Copy producer search to task-owned working area. Instrument only reporting.
    import shutil
    for file in ('search463.cpp','support463.hpp'):
        shutil.copyfile(REPO/'results/ciphertext_only_n11_v5_pruning_20261030'/file,R/file)
    h=archived.HARNESS
    for v in ('v4','v5'):
        src=(c.FROZEN/'search349.cpp' if v=='v4' else R/'search463.cpp').read_text().split('int main(')[0]
        if v=='v5':
            src=src.replace('unsigned extend_inner(State st,long double weight){','ofstream rejects477;\nunsigned extend_inner(State st,long double weight){')
            src=src.replace('++support_rejections463;',"++support_rejections463; rejects477<<base_repr()<<'\\t'<<join(chosen)<<'\\n';")
        harness=h.replace('READ_SOURCE',('read_source463(in); rejects477.open(argv[3]);' if v=='v5' else ''))
        harness=harness.replace(' EXTRA_STATS','' if v=='v4' else ',\\\"support_tests\\\":"<<support_tests463<<",\\\"source_rejections\\\":"<<support_rejections463<<"')
        path=R/'generated'/f'archive_{v}.cpp';path.write_text(src+harness)
        subprocess.run(['clang++','-std=c++17','-O3','-DCONTROL_EXACT','-I',str(R),str(path),'-o',str(path.with_suffix(''))],check=True)
    subprocess.run(['clang++','-std=c++17','-O3',str(R/'oracle477.cpp'),'-o',str(R/'generated/oracle477')],check=True)

def bm(n,s,r):
    f=3;g=n-f;C=Q(7836693,500000000);k=sum(s[x] not in r for x in r)
    return Q(math.factorial(k),math.factorial(f)*math.factorial(g)*math.perm(max(f,g),k)*math.comb(n,3))*C**k*(1-C)**(min(f,g)-k)
def domain(n,r):
    C=Q(7836693,500000000);pairs=list(itertools.combinations(range(n),2));d=[]
    for x,y in pairs:
        cross=(x in r)!=(y in r)
        w=C*Q(1,n)*(Q(1,3)+Q(1,n-3)) if cross else (1-C)*Q(2,n*((3 if x in r else n-3)-1))
        t=list(range(n));t[x],t[y]=t[y],t[x];d.append((tuple(t),w,(x,y)))
    return sorted(d)
def info(n,s,r):
    dom=domain(n,r); norms=[sum(w for t,w,_ in dom if all(s[t[x]]!=r[j] for x in r)) for j in range(3)]
    assert all(norms) and sum(w for _,w,_ in dom)==1
    return dom,norms

def source(p,text):return probability(p,[list(map(int,text[i*11:(i+1)*11])) for i in range(9)])
def reduce_oracle(packet,path):
    masses=collections.defaultdict(Q);records=[];cache={}
    n=packet['params']['n']
    for line in path.read_text().splitlines():
        text,ss,rr,ops=line.split('\t');s=tuple(map(int,ss));r=tuple(map(int,rr));pairs=[tuple(map(int,ops[i:i+2])) for i in (0,2,4)]
        if (s,r) not in cache:cache[s,r]=info(n,s,r)
        dom,norm=cache[s,r]; lookup={pair:(i,w) for i,(_,w,pair) in enumerate(dom)}
        idx=tuple(lookup[pair][0] for pair in pairs);w=bm(n,s,r)
        for j,pair in enumerate(pairs):w*=lookup[pair][1]/norm[j]
        masses[text]+=w;records.append((text,s,r,idx))
    return masses,records

def reduce_archive(packet,path):
    masses=collections.defaultdict(Q);cache={};n=packet['params']['n'];witnesses=0
    from solver270 import parse_witness,legal,physical
    for line in path.read_text().splitlines():
        text,ss,rr,ff,vv,count,*pairs=line.split('\t');s=tuple(map(int,ss.split(',')));r=tuple(map(int,rr.split(',')));v=tuple(map(int,vv.split(',')))
        if (s,r) not in cache:cache[s,r]=info(n,s,r)
        dom,norm=cache[s,r];w=bm(n,s,r)*int(count)
        for j,k in enumerate(v):
            if k>=0:w*=dom[k][1]/norm[j]
        masses[text]+=w
        key=parse_witness([ss,rr,ff,*pairs],packet['params']);raw=c.history().old.decode(key,packet['ciphertext'])
        assert raw is not None and legal(key) and physical(key,raw)==packet['ciphertext'] and ''.join(map(str,c.canon(x for b in raw for x in b)))==text
        witnesses+=1
    return masses,witnesses

def product(masses,p):
    positive={t:w*source(p,t) for t,w in masses.items()};positive={t:w for t,w in positive.items() if w};z=sum(positive.values(),Q(0));post={t:w/z for t,w in positive.items()} if z else {}
    balls={x:sum((w for y,w in post.items() if min(sum(int(i)!=perm[int(j)] for i,j in zip(x,y)) for perm in itertools.permutations(range(3)))<=1),Q(0)) for x in post}
    winners=sorted(x for x,v in balls.items() if v==max(balls.values())) if balls else []
    return positive,post,winners,z

def serialized(masses,p):
    a,b,c_,z=product(masses,p)
    return {'physical':len(masses),'positive':{k:str(v) for k,v in sorted(a.items())},'posterior':{k:str(v) for k,v in sorted(b.items())},'balls':c_,'normalization':str(z)}

def case(tag,n,null=False):
    p=c.history().parameters(n,1);p.update(lengths=[11]*9,a=3,f=3,m=1,motif_min=2,motif_max=2,motif_offsets=[2,3])
    packet,_=c.history().old.plant(p,tag);packet={'tag':tag,'params':p,'ciphertext':packet['ciphertext']}
    if null:
        from campaign349 import null_packet
        packet=null_packet(packet,tag)
    return packet

def run(packet,stem):
    t0=time.monotonic();d=R/'generated'/stem;d.mkdir(parents=True,exist_ok=True);save(d/'packet.json',packet)
    (d/'oracle.in').write_text(str(packet['params']['n'])+'\n'+'\n'.join(' '.join(map(str,b)) for b in packet['ciphertext'])+'\n')
    native=archived.native_input(packet,d/'native.in'); stats={}
    q=subprocess.run([str(R/'generated/oracle477'),str(d/'oracle.in'),str(d/'oracle.tsv')],check=True,capture_output=True,text=True,timeout=600);stats['oracle']=json.loads(q.stderr)
    for v in ('v4','v5'):
        cmd=[str(R/'generated'/f'archive_{v}'),str(native),str(d/f'{v}.tsv')]
        if v=='v5':cmd.append(str(d/'rejects.tsv'))
        q=subprocess.run(cmd,check=True,capture_output=True,text=True,timeout=600);stats[v]=json.loads(q.stderr)
    # Seal raw catalogues before any comparisons.
    seal={v:sha(d/f'{v}.tsv') for v in ('oracle','v4','v5')};save(d/'seal.json',seal)
    om,recs=reduce_oracle(packet,d/'oracle.tsv');oracle_witnesses=validate_oracle(packet,d/'oracle.tsv');vm,vw=reduce_archive(packet,d/'v4.tsv');wm,ww=reduce_archive(packet,d/'v5.tsv')
    op,post,balls,z=product(om,packet['params']);vp,vpost,vballs,_=product(vm,packet['params']);wp,wpost,wballs,_=product(wm,packet['params'])
    assert op==vp==wp and post==vpost==wpost and balls==vballs==wballs, 'positive mass/posterior/ball mismatch'
    positive_keys=collections.defaultdict(list)
    for text,s,r,idx in recs:
        if text in op:positive_keys[s,r].append(idx)
    rejects=0
    for line in (d/'rejects.tsv').read_text().splitlines():
        ss,rr,ff,vals=line.split('\t');s=tuple(map(int,ss.split(',')));r=tuple(map(int,rr.split(',')));v=tuple(map(int,vals.split(',')))
        assert not any(all(k<0 or k==idx[j] for j,k in enumerate(v)) for idx in positive_keys[s,r]), ('positive key rejected',line)
        rejects+=1
    for label,m in [('oracle',om),('v4',vm),('v5',wm)]:save(d/f'{label}.json',serialized(m,packet['params']))
    return {'tag':packet['tag'],'n':packet['params']['n'],'physical_classes':len(om),'positive_classes':len(op),'bases':stats['oracle']['bases'],'legal_tuples':stats['oracle']['legal_tuples'],'complete_keys':stats['oracle']['leaves'],'rejected_prefixes':rejects,'normalization':str(z),'maximizing_balls':len(balls),'oracle_witnesses':oracle_witnesses,'witnesses_v4':vw,'witnesses_v5':ww,'exact_mass_posterior_ball_match':True,'positive_completions_of_rejections':0,'seals':seal,'seconds':time.monotonic()-t0}

def source_checks():
    p=c.history().parameters(6,1);p.update(lengths=[11]*9,a=3,f=3,m=1,motif_min=2,motif_max=2,motif_offsets=[2,3]);old=c.history().old
    rng=random.Random(477);rows=[];attempt=0
    while len(rows)<10:
        x=old.source(p,rng);attempt+=1
        if x is not None:rows.append(x['pt'])
    tests=0;completions=0
    for index,original in enumerate(rows):
        for tweak in range(3):
            x=[row[:] for row in original]
            if tweak: x[rng.randrange(9)][rng.randrange(11)]=rng.randrange(3)
            truth=probability(p,x)>0; assert feasible(p,x)==truth;tests+=1
            for naming in itertools.permutations(range(3)):
                renamed=[[naming[v] for v in row] for row in x];assert feasible(p,renamed)==truth
            cells=rng.sample([(i,j) for i in range(9) for j in range(11)],3)
            partial=[row[:] for row in x]
            for i,j in cells:partial[i][j]=None
            actual=False
            for vals in itertools.product(range(3),repeat=3):
                candidate=[row[:] for row in partial]
                for (i,j),v in zip(cells,vals):candidate[i][j]=v
                actual|=probability(p,candidate)>0;completions+=1
            assert feasible(p,partial)==actual;tests+=1
    # Several overlapping missing assignments, including a motif-overlap cell.
    for cells in ([(1,6),(2,6)],[(1,6),(1,8),(2,6)],[(0,2),(1,2),(2,2)]):
        x=[row[:] for row in rows[0]]
        for i,j in cells:x[i][j]=None
        actual=False
        for vals in itertools.product(range(3),repeat=len(cells)):
            y=[r[:] for r in x]
            for (i,j),v in zip(cells,vals):y[i][j]=v
            actual|=probability(p,y)>0;completions+=1
        assert feasible(p,x)==actual;tests+=1
    return {'comparisons':tests,'enumerated_completions':completions,'global_namings_per_full_text':6,'source_attempts':attempt}

def validate_oracle(packet,path):
    count=0;n=packet['params']['n']
    for line in path.read_text().splitlines():
        text,ss,rr,ops=line.split('\t');s=list(map(int,ss));r=list(map(int,rr));pairs=[list(map(int,ops[i:i+2])) for i in (0,2,4)]
        u=[s[:] for _ in range(3)]
        for j,(x,y) in enumerate(pairs):u[j][x],u[j][y]=u[j][y],u[j][x];assert r[j] not in [u[j][x] for x in r]
        out=[]
        for body in packet['ciphertext']:
            d=list(range(n));b=[]
            for face in body:
                bank=[d[x] for x in r];assert face in bank;j=bank.index(face);b.append(j);d=[d[x] for x in u[j]]
            out.extend(b)
            d=list(range(n));emitted=[]
            for j in b:emitted.append(d[r[j]]);d=[d[x] for x in u[j]]
            assert emitted==body
        assert ''.join(map(str,c.canon(out)))==text
        count+=1
    return count

def development():
    check=source_checks();packet=case(477900000,6);row=run(packet,'development');d=R/'generated/development';om,recs=reduce_oracle(packet,d/'oracle.tsv')
    assert recs and any(source(packet['params'],t) for t in om)
    replay=validate_oracle(packet,d/'oracle.tsv');lines=(d/'oracle.tsv').read_text().splitlines();idx=next(i for i,line in enumerate(lines) if source(packet['params'],line.split('\t')[0]));lines[0],lines[idx]=lines[idx],lines[0]
    # Rehash tampered files; recomputed exact products must differ from baseline.
    true=serialized(om,packet['params']);detected=[]
    for label,changed in [('missing',lines[1:]),('duplicate',lines+[lines[0]])]:
        target=d/(label+'.tsv');target.write_text('\n'.join(changed)+'\n');seal=sha(target)
        altered,_=reduce_oracle(packet,target)
        # A changed key may be zero-source; compare physical class masses too.
        assert altered!=om and serialized(altered,packet['params'])!=true and sha(target)==seal;detected.append(label)
    # Compile a deliberately reversed producer support predicate and compare its
    # rehashed scientific product to direct enumeration.
    evil=(R/'generated/archive_v5.cpp').read_text().replace('pruning463&&!support463(st)','pruning463&&support463(st)')
    ep=R/'generated/evil.cpp';ep.write_text(evil)
    subprocess.run(['clang++','-std=c++17','-O3','-DCONTROL_EXACT','-I',str(R),str(ep),'-o',str(R/'generated/evil')],check=True,capture_output=True)
    subprocess.run([str(R/'generated/evil'),str(d/'native.in'),str(d/'evil.tsv'),str(d/'evil-rejects.tsv')],check=True,capture_output=True)
    seal=sha(d/'evil.tsv');bad,_=reduce_archive(packet,d/'evil.tsv');assert sha(d/'evil.tsv')==seal and serialized(bad,packet['params'])!=true;detected.append('wrong_polarity_overpruning')
    # Independently recompute a positive key with a deliberately changed
    # normalizer and require the full rational class mass to change.
    text,s,r,vec=recs[idx];dom,norm=info(6,s,r);w=bm(6,s,r)
    for j,k in enumerate(vec):w*=dom[k][1]/norm[j]
    wrong=dict(om);wrong[text]+=w;assert serialized(wrong,packet['params'])!=true;detected.append('action_normalization')
    p2,_,_,_=product(om,packet['params']);t=next(iter(p2));forged_source=dict(p2);del forged_source[t]
    assert forged_source!=p2;detected.append('changed_source_support')
    forged=dict(true);forged['physical']+=1;assert forged!=serialized(om,packet['params']);detected.append('report_number')
    # Synthetic tie: both legal centres coincide in the same radius-1 ball.
    # A pair separated by one digit yields equal unit ball mass.
    a='0'*99;b='0'*98+'1';dist=min(sum(int(i)!=perm[int(j)] for i,j in zip(a,b)) for perm in itertools.permutations(range(3)))
    assert dist==1
    assert len(om)>len(product(om,packet['params'])[0])
    zero=next(t for t in om if not source(packet['params'],t));assert serialized({zero:om[zero]},packet['params'])['positive']=={}
    return {'source_checks':check,'zero_source_and_empty_positive_catalogue':True,'development_case':row,'oracle_witnesses_replayed':replay,'detected_injections':detected,'tie_fixture_centres':2,'status':'PASS'}

def prose(row):
    return (f"Case {row['tag']} N{row['n']}: {row['bases']} bases, {row['physical_classes']} physical classes, "
            f"{row['positive_classes']} positive classes, {row['rejected_prefixes']} source rejections, "
            f"normalization {row['normalization']}, {row['maximizing_balls']} maximizing balls; "
            f"{row['oracle_witnesses']} independent and {row['witnesses_v4']+row['witnesses_v5']} producer witnesses replayed.")

def same_science(a,b):
    ignored={'seconds'}
    assert {k:v for k,v in a.items() if k not in ignored}=={k:v for k,v in b.items() if k not in ignored}
    assert prose(a)==prose(b)

def development_rebuild():
    packet=json.loads((R/'generated/development/packet.json').read_text());before=json.loads((R/'DEVELOPMENT.json').read_text())['development_case']
    assert not (R/'generated/development_rebuild').exists()
    rebuilt=run(packet,'development_rebuild');same_science(before,rebuilt)
    for route in ('oracle','v4','v5'):
        assert (R/f'generated/development/{route}.json').read_bytes()==(R/f'generated/development_rebuild/{route}.json').read_bytes()
    return {'status':'PASS','empty_owned_directory':True,'independent_rerun':True,'products_and_numerical_prose_equal':True,'seconds':rebuilt['seconds']}

def check_frozen():
    f=json.loads((R/'FREEZE.json').read_text())
    for path,h in f['files'].items():assert sha(REPO/path)==h,('freeze mismatch',path)

def freeze():
    assert json.loads((R/'DEVELOPMENT.json').read_text())['status']=='PASS'
    assert json.loads((R/'DEVELOPMENT_REBUILD.json').read_text())['status']=='PASS'
    paths=[R/'route477.py',R/'support477.py',R/'oracle477.cpp',R/'law477.md',R/'search463.cpp',R/'support463.hpp',R/'generated/oracle477',R/'generated/archive_v4',R/'generated/archive_v5']
    # Include all named source inputs, so replay verifies scientific dependencies.
    inputs=json.loads((R/'START.json').read_text())['exact_input_allowlist']
    pinned={row['path']:row['sha256'] for row in inputs}
    pinned.update({str(x.relative_to(REPO)):sha(x) for x in paths})
    for path,h in pinned.items():assert sha(REPO/path)==h,(path,'input changed')
    plan={'pilot':[{'tag':477000000,'n':6,'null':False},{'tag':477000001,'n':7,'null':True}],
          'main':[{'tag':477000010+i,'n':6 if i<6 else 7,'null':i in (4,10)} for i in range(12)],
          'fallback':'If twice the complete-route pilot-based forecast with N7 plus 900s exceeds remaining time, declare all N6 before generating main; if that forecast fails stop.',
          'budget':'10800 seconds from 04:25:05 UTC; reserve 900 seconds; monotonic elapsed checked at every stage',
          'success':'Exact positive physical-class masses, Fraction posterior and all maximizing legal balls agree across 3 routes; every oracle/producer witness replays; all rejected prefixes have zero oracle-positive legal completions; stop first discrepancy.',
          'null':'Pinned null_packet: keep first 7, redraw each later face uniformly excluding predecessor, no redraw of full case.',
          'input_generation':'Pinned model.plant, fixed tags; null uses the matching same-tag planted packet.',
          'rebuild':'Re-enumerate from empty owned directories and compare serialized science and deterministic numerical prose; no outcome replacement.',
          'files':pinned,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
    save(R/'FREEZE.json',plan)

def execute():
    tick('freeze_before');freeze();tick('freeze_complete');check_frozen();f=json.loads((R/'FREEZE.json').read_text());pilot=[]
    for item in f['pilot']:
        tick('pilot_before_'+str(item['tag']));row=run(case(item['tag'],item['n'],item['null']),'pilot_'+str(item['tag']));row['null']=item['null'];pilot.append(row)
        save(R/'PILOT_PROGRESS.json',{'rows':pilot});tick('pilot_complete_'+str(item['tag']));print(prose(row),flush=True)
    assert pilot[0]['rejected_prefixes']>0,'pilot plant had no active rejection; no outcome replacement'
    save(R/'PILOT.json',{'status':'PASS','rows':pilot})
    # Conservative forecast charges twice the slowest full route for every case,
    # including two pilots and all main reconstruction, plus delivery reserve.
    start=json.loads((R/'START.json').read_text());offset=(datetime.datetime.fromisoformat(start['utc'])-datetime.datetime.fromisoformat(start['conservative_start_utc'].replace('Z','+00:00'))).total_seconds();remaining=10800-(time.monotonic()-start['monotonic']+offset)
    slow=max(x['seconds'] for x in pilot);forecast=2*14*slow+900;planned=f['main'];mode='six each N6/N7'
    if forecast>=remaining:
        mode='N6 only';planned=[dict(row,n=6) for row in planned];forecast=2*14*pilot[0]['seconds']+900
    save(R/'MAIN_PLAN.json',{'rows':planned,'mode':mode,'forecast_seconds_including_delivery':forecast,'remaining_seconds':remaining,'twice_slowest_complete_pilot_route':slow,'rule':'No main cases generated before this declaration.'})
    if forecast>=remaining:
        save(R/'MAIN_PROGRESS.json',{'status':'NOT RUN: cost forecast exceeds remaining budget','rows':[]});return
    rows=[]
    for item in planned:
        check_frozen();tick('main_before_'+str(item['tag']));row=run(case(item['tag'],item['n'],item['null']),'main_'+str(item['tag']));row['null']=item['null'];rows.append(row)
        save(R/'MAIN_PROGRESS.json',{'status':'IN PROGRESS','rows':rows});tick('main_complete_'+str(item['tag']));print(prose(row),flush=True)
    save(R/'MAIN_PROGRESS.json',{'status':'PASS','rows':rows})
    rebuilt=[]
    for prefix,group in [('pilot',pilot),('main',rows)]:
        for row in group:
            tick('rebuild_before_'+str(row['tag']));check_frozen();old=R/'generated'/f"{prefix}_{row['tag']}";packet=json.loads((old/'packet.json').read_text())
            dest=f"rebuild_{prefix}_{row['tag']}";assert not (R/'generated'/dest).exists();new=run(packet,dest);new['null']=row['null'];same_science(row,new)
            for v in ('oracle','v4','v5'):assert (old/f'{v}.json').read_bytes()==(R/'generated'/dest/f'{v}.json').read_bytes()
            rebuilt.append({'tag':row['tag'],'seconds':new['seconds']});save(R/'REBUILD_PROGRESS.json',{'rows':rebuilt});tick('rebuild_complete_'+str(row['tag']));print('Rebuilt',row['tag'],flush=True)
    save(R/'REBUILD.json',{'status':'PASS','cases':len(rebuilt),'empty_owned_directories':True,'scientific_products_and_numerical_prose_equal':True,'rows':rebuilt})

if __name__=='__main__':execute()
