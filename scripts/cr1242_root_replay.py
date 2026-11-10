"""Post-foundation historical-root sensitivity, with no old module imports.

Only exact deterministic numeric atlas/state functions are extracted into
isolated namespaces. Independent scalar constraint propagation is native.
Old source generators, old roots, solvers and initialization never execute.
"""
from cr1242_run import *
from cr1242_skeleton import load_raw
from functools import lru_cache
import ast

def extract(path,functions,constants,namespace):
    tree=ast.parse(read(path,'post-freeze numeric atlas primitive for requested historical root replay').decode())
    selected=[]
    for n in tree.body:
        if isinstance(n,ast.FunctionDef) and n.name in functions:selected.append(n)
        elif isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id in constants for t in n.targets):selected.append(n)
    exec(compile(ast.Module(body=selected,type_ignores=[]),path,'exec'),namespace)

def namespaces():
    common=dict(L=spec()['lengths'],ABC='abcdefghijklmnopqrstuvwxyz ',itertools=itertools,hashlib=hashlib,math=math,lru_cache=lru_cache)
    a=dict(common)
    extract('scripts/s3c1230_models.py',{'cls','designs','context','advance','rotate7','atlas'},{'PERSONAS','NAMES','STATE_RULES','ALIGN'},a)
    extract('scripts/s3c1230_transport.py',{'source_slot','no_double_transport','body_atlases','atlas_for'},{'ENTRANCES'},a)
    b=dict(common)
    extract('scripts/m108_1216_models.py',{'rotate7','atlas'},set(),b)
    extract('scripts/m110_1228_models.py',{'designs','fields','field','boundaries','phase','context','advance','fixed_sigma'},{'PERSONAS','SPECS'},b)
    layout=json.loads(read('/Users/vycdev/code/NoitaEyePuzzle-lane3/generated/m110_1228/inputs/physical_layout.json','physical row coordinates for requested1228replay only'))['body_trigram_coordinates']
    (GEN/'historical_layout.json').write_text(json.dumps(layout))
    b['layout']=lambda:layout
    c=dict(b)
    extract('scripts/m110_1228_tail_models.py',{'proposal','boundaries','phase','context','advance'},{'MODELS'},c)
    tailmeta=load('results/marathon110_1228_20261109/TAIL1228.json','affected1228tail membership metadata')
    tail=[]
    for r in tailmeta['results']:
        v=load(r['path'],'affected1228tail root-result descriptor, no prior solver output text')
        if v.get('Eye')!='REJECTS':continue
        d=c['proposal'](v['index']);assert d['name']==v['name'];tail.append(d)
    assert len(tail)==72
    return a,b,c,tail

@lru_cache(None)
def state_paths1230(index,n,advance):
    states={0}
    for _ in range(n):states={advance(index,s,z) for s in states for z in range(27)}
    return tuple(states)

def tables1230(d,key,ns):
    table=[];i=d['index']
    for b,n in enumerate(ns['L']):
        for t in range(n):
            elapsed=t-max(v for v in [0,28,36] if v<=t)
            states=state_paths1230(i,elapsed,ns['advance'])
            contexts={ns['context'](i,s) for s in states};atlas=ns['atlas_for'](d,key,b,t);row=[-1]*83
            for q in contexts:
                for z in range(27):row[atlas[3*z+q if i%2==0 else z+27*q]]=z
            table.append(row)
    return table,[-1]*83

def tables1228(d,key,ns):
    table=[]
    for b,n in enumerate(ns['L']):
        states={0}
        for t in range(n):
            if t in ns['boundaries'](d,b):states={0}
            contexts={ns['context'](d,b,t,s) for s in states};atlas=ns['atlas'](d['atlas_index'],key,ns['phase'](d,b,t));row=[-1]*83
            for q in contexts:
                for z in range(27):row[atlas[3*z+q]]=z
            table.append(row)
            states={ns['advance'](d,b,t,s,z) for s in states for z in range(27)}
    fixed=[-1]*83
    if d['route']=='c':
        for x,g in enumerate(ns['fixed_sigma'](d)):fixed[g]=x
    return table,fixed

def tables1228tail(d,key,ns):
    table=[]
    for b,n in enumerate(ns['L']):
        for t in range(n):
            contexts={ns['context'](d,b,t,0)} if t in ns['boundaries'](d,b) else {0,1,2}
            atlas=ns['atlas'](d['atlas_index'],key,ns['phase'](d,b,t));row=[-1]*83
            for q in contexts:
                for z in range(27):row[atlas[3*z+q]]=z
            table.append(row)
    return table,[-1]*83

def positive_control(d,key,ns,groups,seed,family,table):
    rng=random.Random(seed);plain=[[0]*n for n in ns['L']]
    for row in groups:
        z=rng.randrange(27)
        for b,t in row:plain[b][t]=z
    if d.get('kind')=='FLETCHER':
        private={tuple(row[0]) for row in groups if len(row)==1}
        for b,row in enumerate(plain):
            positions=[t for t in range(len(row)-2) if (b,t) in private]
            p,q=next((p,q) for p in positions for q in positions if q>p and math.gcd(q-p,27)==1)
            # Keep tied terminal cells fixed; repair two private payload
            # letters by the exact invertible2x2checksum equations mod27.
            residual=(row[-2]-sum(row[:-2]))%27
            weighted=(row[-1]-sum((t+1)*z for t,z in enumerate(row[:-2])))%27
            dq=(weighted-(p+1)*residual)*pow(q-p,-1,27)%27
            dp=(residual-dq)%27
            row[p]=(row[p]+dp)%27;row[q]=(row[q]+dq)%27
            assert row[-2]==sum(row[:-2])%27 and row[-1]==sum((t+1)*z for t,z in enumerate(row[:-2]))%27
    assert all(len({plain[b][t] for b,t in row})==1 for row in groups)
    sigma=rng.sample(range(83),83) if d.get('route')!='c' else ns['fixed_sigma'](d)
    ct=[];flatplain=[]
    for b,row in enumerate(plain):
        state=0
        for t,z in enumerate(row):
            if family=='1230':
                if t in [0,28,36]:state=0
                atlas=ns['atlas_for'](d,key,b,t);slot=ns['source_slot'](d['index'],state,z);physical=atlas[slot]
                state=ns['advance'](d['index'],state,z)
            else:
                if t in ns['boundaries'](d,b):state=0
                atlas=ns['atlas'](d['atlas_index'],key,ns['phase'](d,b,t));physical=atlas[3*z+ns['context'](d,b,t,state)]
                state=ns['advance'](d,b,t,state,z)
            assert table[len(ct)][physical]==z
            ct.append(sigma[physical]);flatplain.append(z)
    return ct,dict(seed=seed,plaintext_sha256=hashlib.sha256(bytes(flatplain)).hexdigest(),ciphertext_sha256=hashlib.sha256(bytes(ct)).hexdigest(),key_sha256=hashlib.sha256(bytes(sigma)).hexdigest(),source_groups_exact=True,chronological_image_witness=True)

def labels(groups,lengths):
    lookup={tuple(cell):j for j,row in enumerate(groups) for cell in row}
    return [lookup[b,t] for b,n in enumerate(lengths) for t in range(n)]

def prepare_replay():
    checkpoint('affected_root_replay_prepare')
    old=load(OUT/'S3_CONTRACT_REPLAY1242.json');new=load(OUT/'SKELETON_FREEZE1242.json')
    lengths=spec()['lengths'];classes=[labels(v['classes'],lengths) for v in [old,new]]
    cts=[[v for row in load_raw(label) for v in row] for label in ['Eye']+[f'parent{i}' for i in range(8)]]
    a,b,c,tail=namespaces();meta=load('results/s3cont_1230_20261109/PINS1230.json','historical host descriptors for root sensitivity only')
    jobs=[]
    for family,designs,ns,tablefn in [('1230',meta['hosts'],a,tables1230),('1228',b['designs'](),b,tables1228),('1228tail',tail,c,tables1228tail)]:
        for d in designs:
            keys=d['orientation_keys'] if family=='1230' else d['keys']
            for key in keys:
                checkpoint('affected_root_table_launch',family=family,host=d['name'],orientation=key)
                table,fixed=tablefn(d,key,ns)
                positives=[];witnesses=[]
                for sk,groups in enumerate([old['classes'],new['classes']]):
                    ct,wit=positive_control(d,key,ns,groups,1242000005000+2*len(jobs)+sk,family,table)
                    positives.append(ct);witnesses.append(wit)
                label=f"roots_{family}_{d['name']}_{key}";inp=GEN/'root_inputs'/f'{label}.txt';inp.parent.mkdir(exist_ok=True)
                vals=[1243,sum(lengths),len(cts)+2,len(classes)]+fixed+[v for row in classes for v in row]+[v for row in table for v in row]+[v for row in cts+positives for v in row]
                payload=' '.join(map(str,vals))+'\n'
                if inp.exists():assert inp.read_text()==payload,'precheck cache changed: '+label
                else:inp.write_text(payload)
                jobs.append(dict(family=family,host=d['name'],key=key,input=str(inp.relative_to(ROOT)),label=label,sha256=hashlib.sha256(inp.read_bytes()).hexdigest(),positive_witnesses=witnesses))
    (GEN/'root_jobs.json').write_text(json.dumps(jobs))
    # Full per-orientation witness metadata is bulk, not a multi-megabyte receipt.
    dump('ROOT_REPLAY_INPUTS1242.json',dict(utc=utc(),jobs_count=len(jobs),jobs_manifest_sha256=hashlib.sha256((GEN/'root_jobs.json').read_bytes()).hexdigest(),contracts=['S3:109+17+252=378','discovery:109+32+263=404'],packet_order=['Eye']+[f'parent{i}' for i in range(8)]+['new_old_source_positive','new_discovery_source_positive'],
          scope='Exact1230parentcohort for both families;1228historical parents were a different cohort and are not relabelled. Source/code primitives read only after independent foundation freezes. No TC/K0work or full unknown-key decoding.'))
    checkpoint('affected_root_replay_inputs_frozen',orientations=len(jobs))

def runroot(j):
    inp=ROOT/j['input'];out=GEN/'root_outputs'/f"{j['label']}.json";out.parent.mkdir(exist_ok=True)
    if out.exists():raise RuntimeError('refuse root overwrite')
    record(inp,'native independent root input opened by the named child')
    r=subprocess.run([str(GEN/'root_replay'),str(inp),str(out)],cwd=ROOT,env=ENV,capture_output=True,timeout=60)
    assert r.returncode==0,r.stderr
    result=load(out,'independent scalar root sensitivity output')
    for sk in range(2):assert not next(x for x in result['rows'] if x['packet']==9+sk and x['skeleton']==sk)['rejects'],j['label']
    return dict(**j,output=str(out.relative_to(ROOT)),output_sha256=hashlib.sha256(out.read_bytes()).hexdigest(),rows=result)

def run_replay():
    checkpoint('affected_root_replay_start')
    jobs=load(GEN/'root_jobs.json')
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:rows=list(ex.map(runroot,jobs))
    summary={}
    for family in ['1228','1228tail','1230']:
        selected=[r for r in rows if r['family']==family]
        hosts=sorted({r['host'] for r in selected});table=[]
        for host in hosts:
            hh=[r for r in selected if r['host']==host];statuses=[]
            for packet_index in range(9):
                ss=[]
                for sk in range(2):ss.append('REJECTS' if all(next(x for x in r['rows']['rows'] if x['packet']==packet_index and x['skeleton']==sk)['rejects'] for r in hh) else 'SURVIVES')
                statuses.append(dict(packet='Eye' if packet_index==0 else f'parent{packet_index-1}',S3=ss[0],discovery=ss[1]))
            table.append(dict(host=host,orientations=len(hh),packets=statuses))
        summary[family]=table
    dump('ROOT_REPLAY1242.json',dict(utc=utc(),orientation_packets=sum(len(r['rows']['rows']) for r in rows),actual_orientation_checks=len(rows)*18,fresh_physical_positive_controls=2*len(rows),families=summary,qualification='A root survivor is UNKNOWN for complete model feasibility. New source contract is not a historical correction or a broader exclusion. All numerical roots are structural, with no text selected. Random mechanical positives are engineering controls, not natural-prose recovery-gate plants.'))
    # Keep bulk orientation certificates ignored and pin them compactly.
    (GEN/'root_full_results.json').write_text(json.dumps(rows))
    checkpoint('affected_root_replay_complete',orientations=len(rows))

if __name__=='__main__':
    if sys.argv[1]=='prepare':prepare_replay()
    else:run_replay()
