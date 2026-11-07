"""Batch sound menu prefilter. Unmodified1174 preparation and propagation."""
from pg1178_common import *
import struct

def menu_entries(rung):
    d=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/generated/tf1172/menu')
    n=int(rung[1:]);arms={};stats={}
    for kind,fn in [('real','FULL_MENU4096.json'),('decoy','FULL_DECOYS4096.json'),('null64','NULL_MENU64.json')]:
        raw=read(d/fn);seen=set();rows=[]
        for index,e in enumerate(raw):
            crib=[[ABC.index(c) for c in s[:min(n,OPEN[b])]] for b,s in enumerate(e['prefixes'])]
            signature=tuple(tuple(row) for row in crib)
            if signature in seen:continue
            seen.add(signature);rows.append(dict(id=e['id'],original_index=index,crib=crib))
        arms[kind]=rows;stats[kind]=dict(raw=len(raw),unique=len(rows),merged=len(raw)-len(rows))
    return arms,stats

def setup_filter(ct,tag):
    base=G/'menu'/f'{tag}.base.bin';tick=time.monotonic()
    sizes=solver.prepare(dict(name='POLEFIX17',ct=ct),base)
    return base,dict(seconds=time.monotonic()-tick,initial=sizes,binary=pin(base))

def filter_batch(ct,entries,tag,cap=15,base=None):
    tick=time.monotonic()
    if base is None:base,prep=setup_filter(ct,tag)
    else:prep=None
    rp=G/'menu'/f'{tag}.requests.bin';out=G/'menu'/f'{tag}.filter.jsonl'
    with rp.open('wb') as f:
        f.write(struct.pack('<i',len(entries)))
        for entry in entries:
            constraints=[]
            for b,row in enumerate(entry['crib']):
                for t,a in enumerate(row):constraints.append((phase('POLEFIX17',b,t),ct[b][t],-1 if t<49 else b,a))
            f.write(struct.pack('<i',len(constraints)))
            for x in constraints:f.write(struct.pack('<iiii',*x))
    receipt=G/'logs'/f'{tag}.prefilter.monitor.json';log=G/'logs'/f'{tag}.prefilter.log'
    cmd=[PY,str(ROOT/'scripts/pg1178_native_limit.py'),'--cap',str(cap*len(entries)+20),'--memory',str(6*1024**3),'--mode','libproc','--receipt',str(receipt),'--',str(G/'pg1178_prefilter_v2'),str(base),str(G/'menu/forward.bin'),str(rp),str(out),str(cap),'0']
    with log.open('w') as f:p=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT)
    mon=read(receipt);assert mon['reaped'];assert mon['reason']=='EXIT',(tag,mon)
    rows=[json.loads(line) for line in out.read_text().splitlines()];assert len(rows)==len(entries)
    for e,r in zip(entries,rows):r.update(id=e['id'])
    return rows,dict(seconds=time.monotonic()-tick,preparation=prep,monitor=mon,output=pin(out),requests=pin(rp),branch_nodes=0)

def build():
    clock('prefilter_build_before')
    subprocess.run(['clang++','-O3','-std=c++17','-I',str(ROOT/'scripts'),str(ROOT/'scripts/pg1178_prefilter_v2.cpp'),'-o',str(G/'pg1178_prefilter_v2')],check=True,env=os.environ.copy())
    fw=np.load((G/'catalog_POLEFIX17').with_suffix('.forward.npy'));K=len(fw)
    with (G/'menu/forward.bin').open('wb') as f:
        f.write(struct.pack('<i',K))
        for ctx in range(-1,9):
            fc=fw if ctx==-1 else np.array(chart(ctx),dtype=np.uint8)[fw]
            f.write(fc.tobytes())
    write(R/'PREFILTER_BUILD_V2_1178.json',dict(binary=pin(G/'pg1178_prefilter_v2'),forward=pin(G/'menu/forward.bin'),inherited_source=pin(ROOT/'scripts/np1174_native.cpp'),source=pin(ROOT/'scripts/pg1178_prefilter_v2.cpp'),soundness='Initial supports equal1174prepare without crib. Each supplied letter intersects the same per-phase/per-glyph support with exactly its chart-transformed forward singleton. The inherited propagate is iterated with per-candidate phase-domain injective matching; a candidate with no phase-local matching cannot extend to a global legal naming. This repeats to a fixed point. The inherited global83-coordinate perfect matching also runs. No branching/search is invoked. Every full witness survives every restriction; CAPPED is retained as a survivor. SURVIVE is not SAT.'))

if __name__=='__main__':build()
