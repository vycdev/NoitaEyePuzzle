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
    extract('scripts/s3c1230_models.py',{'cls','designs','context','advance','rotate7','atlas'},{'PERSONAS','NAMES','STATE_RULES'},a)
    extract('scripts/s3c1230_transport.py',{'source_slot','no_double_transport','body_atlases','atlas_for'},{'ENTRANCES'},a)
    b=dict(common)
    extract('scripts/m108_1216_models.py',{'rotate7','atlas'},set(),b)
    extract('scripts/m110_1228_models.py',{'designs','fields','field','boundaries','phase','context','advance','fixed_sigma'},{'PERSONAS','SPECS'},b)
    layout=json.loads(read('/Users/vycdev/code/NoitaEyePuzzle-lane3/generated/m110_1228/inputs/physical_layout.json','physical row coordinates for requested1228replay only'))['body_trigram_coordinates']
    (GEN/'historical_layout.json').write_text(json.dumps(layout))
    b['layout']=lambda:layout
    return a,b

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

def labels(groups,lengths):
    lookup={tuple(cell):j for j,row in enumerate(groups) for cell in row}
    return [lookup[b,t] for b,n in enumerate(lengths) for t in range(n)]

def prepare_replay():
    checkpoint('affected_root_replay_prepare')
    old=load(OUT/'S3_CONTRACT_REPLAY1242.json');new=load(OUT/'SKELETON_FREEZE1242.json')
    lengths=spec()['lengths'];classes=[labels(v['classes'],lengths) for v in [old,new]]
    cts=[[v for row in load_raw(label) for v in row] for label in ['Eye']+[f'parent{i}' for i in range(8)]]
    a,b=namespaces();meta=load('results/s3cont_1230_20261109/PINS1230.json','historical host descriptors for root sensitivity only')
    jobs=[]
    for family,designs,ns,tablefn in [('1230',meta['hosts'],a,tables1230),('1228',b['designs'](),b,tables1228)]:
        for d in designs:
            keys=d['orientation_keys'] if family=='1230' else d['keys']
            for key in keys:
                checkpoint('affected_root_table_launch',family=family,host=d['name'],orientation=key)
                table,fixed=tablefn(d,key,ns)
                label=f"roots_{family}_{d['name']}_{key}";inp=GEN/'root_inputs'/f'{label}.txt';inp.parent.mkdir(exist_ok=True)
                vals=[1243,sum(lengths),len(cts),len(classes)]+fixed+[v for row in classes for v in row]+[v for row in table for v in row]+[v for row in cts for v in row]
                inp.write_text(' '.join(map(str,vals))+'\n')
                jobs.append(dict(family=family,host=d['name'],key=key,input=str(inp.relative_to(ROOT)),label=label,sha256=hashlib.sha256(inp.read_bytes()).hexdigest()))
    (GEN/'root_jobs.json').write_text(json.dumps(jobs))
    dump('ROOT_REPLAY_INPUTS1242.json',dict(utc=utc(),jobs=jobs,contracts=['S3:109+17+252=378','discovery:109+32+263=404'],packet_order=['Eye']+[f'parent{i}' for i in range(8)],
          scope='Exact1230parentcohort for both families;1228historical parents were a different cohort and are not relabelled. Source/code primitives read only after independent foundation freezes. No TC/K0work or full unknown-key decoding.'))
    checkpoint('affected_root_replay_inputs_frozen',orientations=len(jobs))

def runroot(j):
    inp=ROOT/j['input'];out=GEN/'root_outputs'/f"{j['label']}.json";out.parent.mkdir(exist_ok=True)
    if out.exists():raise RuntimeError('refuse root overwrite')
    r=subprocess.run([str(GEN/'root_replay'),str(inp),str(out)],cwd=ROOT,env=ENV,capture_output=True,timeout=60)
    assert r.returncode==0,r.stderr
    return dict(**j,output=str(out.relative_to(ROOT)),output_sha256=hashlib.sha256(out.read_bytes()).hexdigest(),rows=load(out,'independent scalar root sensitivity output'))

def run_replay():
    checkpoint('affected_root_replay_start')
    jobs=load(GEN/'root_jobs.json')
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:rows=list(ex.map(runroot,jobs))
    summary={}
    for family in ['1228','1230']:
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
    dump('ROOT_REPLAY1242.json',dict(utc=utc(),orientation_packets=sum(len(r['rows']['rows']) for r in rows),families=summary,qualification='A root survivor is UNKNOWN for complete model feasibility. New source contract is not a historical correction or a broader exclusion. All numerical roots are structural, with no text selected.'))
    # Keep bulk orientation certificates ignored and pin them compactly.
    (GEN/'root_full_results.json').write_text(json.dumps(rows))
    checkpoint('affected_root_replay_complete',orientations=len(rows))

if __name__=='__main__':
    if sys.argv[1]=='prepare':prepare_replay()
    else:run_replay()
