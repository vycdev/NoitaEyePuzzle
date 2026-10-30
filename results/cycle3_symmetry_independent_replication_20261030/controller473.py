import os,sys,json,time,subprocess,hashlib,datetime
from pathlib import Path
from independent473 import *
R=Path(__file__).resolve().parent; G=R/'generated'; PY=sys.executable
os.environ.update({k:'1' for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','PYTHONDONTWRITEBYTECODE']})
def dump(p,x): p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def worker(packetfile,arm,outfile,control=None):
    start=time.monotonic(); p=json.loads(Path(packetfile).read_text()); supplied=json.loads(Path(control).read_text()) if control else None
    if arm.startswith('own'):
        key=(tuple(supplied['deck']),tuple(map(tuple,supplied['actions']))) if supplied else None
        t=time.monotonic(); e=Encoding(p,arm.endswith('sym'),key); build=time.monotonic()-t
        cnf=Path(outfile).with_suffix('.cnf'); t=time.monotonic()
        with cnf.open('w') as f:
            f.write(f'p cnf {e.top} {len(e.cnf)}\n')
            for clause in e.cnf: f.write(' '.join(map(str,clause))+' 0\n')
        write=time.monotonic()-t; t=time.monotonic()
        with Solver(name='cadical195',bootstrap_with=e.cnf) as solver:
            load=time.monotonic()-t; t=time.monotonic(); status=solver.solve(); solve=time.monotonic()-t
            k=e.model_key(solver.get_model()) if status else None
        result={'status':'SAT' if status else 'UNSAT_UNCERTIFIED','variables':e.top,'clauses':len(e.cnf),'symmetry_clauses':e.extra,'build_s':build,'write_s':write,'load_s':load,'solve_s':solve}
        if k: result['key']={'deck':list(k[0]),'actions':[list(x) for x in k[1]]}
    else:
        sys.path.insert(0,str(G/'reference')); os.environ['STEP452_STORAGE']=str(G/'reference_storage')
        import experiment as ref
        result=ref.engine(p,'variant' if arm.endswith('sym') else 'baseline',supplied,cnf=Path(outfile).with_suffix('.cnf'))
        result['symmetry_clauses']=(len(unseen(p))-1)*p['n']*(p['n']+1)//2 if len(unseen(p))>=2 and arm.endswith('sym') else 0
    if result['status']=='SAT':
        k=(tuple(result['key']['deck']),tuple(map(tuple,result['key']['actions'])))
        assert physical(p,k)==p['cipher']
        if arm.endswith('sym'): assert k[0]==canonical(k[0],unseen(p))
        result['physical_valid']=True
    result.update(arm=arm,elapsed_worker_s=time.monotonic()-start,unseen=unseen(p),packet_sha256=digest(Path(packetfile)))
    dump(Path(outfile),result)
def run(packet,arm,out,control=None,cap=300):
    out.parent.mkdir(parents=True,exist_ok=True); start=time.monotonic(); args=[PY,__file__,'worker',str(packet),arm,str(out)]
    if control: args.append(str(control))
    try:
        result=subprocess.run(args,timeout=cap,capture_output=True,text=True,env=os.environ)
        if result.returncode: data={'status':'ERROR','error':result.stderr[-4000:]}
        else: data=json.loads(out.read_text())
    except subprocess.TimeoutExpired: data={'status':'UNKNOWN','reason':'end-to-end cap'}
    data.update(end_to_end_s=time.monotonic()-start,cap_s=cap,arm=arm,packet_sha256=digest(packet))
    dump(out,data); return data
if __name__=='__main__':
    if sys.argv[1]=='worker': worker(*sys.argv[2:])
