"""Post-freeze development audit; no fresh packets or frozen-route changes."""
import ast,collections,datetime,hashlib,importlib.util,itertools,json,math,os,pathlib,subprocess,sys,time,types
from fractions import Fraction as Q
R=pathlib.Path(__file__).resolve().parent; REPO=R.parents[1]
os.environ['TMPDIR']=str(R/'generated/tmp')
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[key]='1'
sys.dont_write_bytecode=True
D=R/'generated/continuation_audit';D.mkdir(parents=True,exist_ok=True)

def tick(stage):
    if os.environ.get('AUDIT477_REPLAY')=='1':return
    start=json.loads((R/'START.json').read_text());now=time.monotonic()
    off=(datetime.datetime.fromisoformat(start['utc'])-datetime.datetime.fromisoformat(start['conservative_start_utc'].replace('Z','+00:00'))).total_seconds()
    elapsed=now-start['monotonic']+off
    if elapsed>=9900:raise RuntimeError('reserved final 900 seconds reached')
    with (R/'CONTINUATION_CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'awake_seconds':elapsed})+'\n')

def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')

def load_model(path,name):
    assert path=='results/differential_crib_solver_20261029/model.py'
    spec=importlib.util.spec_from_file_location(name,REPO/path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
common=types.ModuleType('common');common.load=load_model;sys.modules['common']=common
sys.path.insert(0,str(REPO/'results/full_partition_scaling_20261029'))
from source_probability import probability
from source_bounds import parameters,old

def canonical(seq):
    m={};return ''.join(str(m.setdefault(x,len(m))) for x in seq)
def decode_and_replay(packet,line):
    text,ss,rr,ops=line.split('\t');n=packet['params']['n'];s=list(map(int,ss));reads=list(map(int,rr));pairs=[tuple(map(int,ops[i:i+2])) for i in (0,2,4)]
    action=[s[:] for _ in range(3)]
    for j,(x,y) in enumerate(pairs):
        action[j][x],action[j][y]=action[j][y],action[j][x]
        assert reads[j] not in [action[j][r] for r in reads]
    raw=[]
    for body in packet['ciphertext']:
        d=list(range(n));decoded=[]
        for face in body:
            j=next((j for j,r in enumerate(reads) if d[r]==face),None);assert j is not None
            decoded.append(j);d=[d[x] for x in action[j]]
        raw.extend(decoded);d=list(range(n));encrypted=[]
        for j in decoded:encrypted.append(d[reads[j]]);d=[d[x] for x in action[j]]
        assert encrypted==body
    assert canonical(raw)==text
    return text,tuple(s),tuple(reads),pairs

def swap_weight(n,region,x,y):
    cross=Q(7836693,500000000);f=len(region);g=n-f
    if (x in region)!=(y in region):return cross*Q(1,n)*(Q(1,f)+Q(1,g))
    return (1-cross)*Q(2,n*((f if x in region else g)-1))

def contribution(n,s,r,pairs,normal_factor=Q(1)):
    f=3;g=n-f;cross=Q(7836693,500000000);k=sum(s[x] not in r for x in r)
    v=Q(math.factorial(k),math.factorial(f)*math.factorial(g)*math.perm(max(f,g),k)*math.comb(n,3))*cross**k*(1-cross)**(min(f,g)-k)
    for j,(x,y) in enumerate(pairs):
        normal=Q(0)
        for a,b in itertools.combinations(range(n),2):
            u=list(s);u[a],u[b]=u[b],u[a]
            if all(u[q]!=r[j] for q in r):normal+=swap_weight(n,r,a,b)
        v*=swap_weight(n,r,x,y)/(normal*normal_factor)
    return v

def score(packet,lines,normal_factor=Q(1),drop_support=None):
    masses=collections.defaultdict(Q);n=packet['params']['n']
    for line in lines:
        text,s,r,pairs=decode_and_replay(packet,line);masses[text]+=contribution(n,s,r,pairs,normal_factor)
    positive={}
    for t,w in masses.items():
        source=probability(packet['params'],[list(map(int,t[i:i+11])) for i in range(0,99,11)])
        if t==drop_support:source=Q(0)
        if source:positive[t]=w*source
    return dict(masses),positive

def ball_winners(weights):
    radius=1; perms=list(itertools.permutations(range(3)));balls={}
    for a in weights:
        balls[a]=sum((w for b,w in weights.items() if min(sum(int(x)!=p[int(y)] for x,y in zip(a,b)) for p in perms)<=radius),Q(0))
    return sorted(k for k,v in balls.items() if v==max(balls.values())) if balls else []

def generate_development():
    p=parameters(6,1);p.update(lengths=[11]*9,a=3,f=3,m=1,motif_min=2,motif_max=2,motif_offsets=[2,3])
    q,_=old.plant(p,477900000);packet={'tag':477900000,'params':p,'ciphertext':q['ciphertext']}
    raw=D/'packet.in';raw.write_text('6\n'+'\n'.join(' '.join(map(str,b)) for b in packet['ciphertext'])+'\n')
    subprocess.run(['clang++','-std=c++17','-O3',str(R/'oracle477.cpp'),'-o',str(D/'oracle')],check=True,capture_output=True)
    subprocess.run([str(D/'oracle'),str(raw),str(D/'baseline.tsv')],check=True,capture_output=True)
    # Parse only the literal harness from the named archived file; never import
    # its unlisted controls349 dependency.
    tree=ast.parse((REPO/'results/ciphertext_only_n11_v5_pruning_20261030/controls463.py').read_text())
    harness=next(ast.literal_eval(x.value) for x in tree.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='HARNESS' for t in x.targets))
    src=(R/'search463.cpp').read_text().split('int main(')[0].replace('pruning463&&!support463(st)','pruning463&&support463(st)')
    harness=harness.replace('READ_SOURCE','read_source463(in);').replace(' EXTRA_STATS','')
    (D/'evil.cpp').write_text(src+harness)
    subprocess.run(['clang++','-std=c++17','-O3','-DCONTROL_EXACT','-I',str(R),str(D/'evil.cpp'),'-o',str(D/'evil')],check=True,capture_output=True)
    source=[p['motif_min'],p['motif_max'],*p['motif_offsets'],*p['prefix'],len(p['forks'])]
    for t,g,children in p['forks']:
        source.extend([t,len(children)])
        for ch in children:source.extend([len(ch),*ch])
    native=D/'native.in';native.write_text(' '.join(map(str,[p['n'],p['a'],p['f'],p['m']]))+'\n'+'\n'.join(' '.join(map(str,[len(b),*b])) for b in packet['ciphertext'])+'\n'+' '.join(map(str,source))+'\n')
    subprocess.run([str(D/'evil'),str(native),str(D/'evil.tsv')],check=True,capture_output=True)
    return packet

def main():
    tick('supplement_before');packet=generate_development();lines=(D/'baseline.tsv').read_text().splitlines();mass,positive=score(packet,lines)
    expected=json.loads((R/'DEVELOPMENT.json').read_text())['development_case']
    assert len(mass)==expected['physical_classes'] and len(positive)==expected['positive_classes'] and str(sum(positive.values(),Q(0)))==expected['normalization'] and len(ball_winners(positive))==expected['maximizing_balls']
    selected=next(t for t in positive);i=next(i for i,line in enumerate(lines) if line.split('\t')[0]==selected)
    tests={}
    for label,mut in [('missing',lines[:i]+lines[i+1:]),('duplicate',lines+[lines[i]])]:
        path=D/(label+'.tsv');path.write_text('\n'.join(mut)+'\n' if mut else '');seal=digest(path)
        _,found=score(packet,path.read_text().splitlines());assert found!=positive and digest(path)==seal
        tests[label]={'detected':True,'rehash':seal,'independent_recompute':True}
    # Wrong per-letter denominator is an actual altered reducer run on every key.
    altered_mass,altered=score(packet,lines,normal_factor=Q(2));assert altered!=positive
    save(D/'altered_normalization.json',{'positive':{k:str(v) for k,v in altered.items()}})
    tests['altered_normalization']={'detected':True,'rehash':digest(D/'altered_normalization.json'),'ratio':str(altered[selected]/positive[selected])}
    # Substitute a source-support rule inside a full recomputation, not a manifest comparison.
    _,altered=score(packet,lines,drop_support=selected);assert altered!=positive
    save(D/'altered_source.json',{'positive':{k:str(v) for k,v in altered.items()}})
    tests['changed_source_support']={'detected':True,'rehash':digest(D/'altered_source.json')}
    # Use existing physically legal keys and impose a test posterior with equal
    # artificial weights; both are legal even though one has zero actual source.
    legal_ties={t:Q(1,2) for t in mass};assert len(legal_ties)==2
    tied=ball_winners(legal_ties);assert set(tied)==set(legal_ties)
    save(D/'tie_test.json',{'weights':{k:str(v) for k,v in legal_ties.items()},'winners':tied,'source':'artificial equal weights on two replayed legal development witnesses'})
    tests['tied_legal_ball_centres']={'detected':True,'centres':len(tied),'rehash':digest(D/'tie_test.json')}
    report={'physical_classes':len(mass),'positive_classes':len(positive),'normalization':str(sum(positive.values(),Q(0))),'maximizing_balls':len(ball_winners(positive))}
    changed=dict(report);changed['physical_classes']+=1;save(D/'report_changed.json',changed);sealed=digest(D/'report_changed.json')
    independent={'physical_classes':len(score(packet,lines)[0]),'positive_classes':len(score(packet,lines)[1]),'normalization':str(sum(score(packet,lines)[1].values(),Q(0))),'maximizing_balls':len(ball_winners(score(packet,lines)[1]))}
    assert json.loads((D/'report_changed.json').read_text())!=independent and digest(D/'report_changed.json')==sealed
    tests['changed_report_number']={'detected':True,'rehash':sealed}
    # Reversed compiled producer predicate from pre-freeze development run.
    evil=(D/'evil.tsv').read_text();assert not evil and positive
    tests['wrong_polarity']={'detected':True,'rehash':digest(D/'evil.tsv')}
    tick('supplement_complete')
    save(R/'CONTINUATION_AUDIT.json',{'status':'PASS post-freeze development audit only','tests':tests,'baseline':report,'notes':'No fresh packets or main cases generated. Test tie weights are artificial; one legal class has zero frozen source. Code never imports controls463 or controls349.'})
    print(json.dumps(tests,indent=2),flush=True)
if __name__=='__main__':main()
