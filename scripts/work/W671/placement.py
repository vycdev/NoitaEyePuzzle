"""Actual default positions under the published placement model, no game access."""
import ast
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import time
from count import A, S, P, INV, native, save
from provenance import PRE, WORLDS, rows, XOR


def masks():
    # Parse a public constant as a literal. Do not execute downloaded Python.
    src=Path('generated/work_W671/map.txt').read_bytes()
    assert hashlib.sha256(src).hexdigest()=='16c58d43dcc4310999950c2a5e60828fc265a44b90ec2615a2fae2acb5f1a552'
    tree=ast.parse(src)
    assignment=next(n for n in tree.body if isinstance(n,ast.Assign)
                    and isinstance(n.targets[0],ast.Name) and n.targets[0].id=='map_ng')
    original=sum(ast.literal_eval(assignment.value.args[0]),[])
    desc=json.loads(Path('results/eye_placement_trace_20261025/MAP_AND_COMMUNITY.json').read_text())
    out={}
    for info in desc['archives']:
        grid=original.copy()
        for diff in info['original_mask_differences']:
            idx=70*diff['y']+diff['x']
            assert grid[idx]==diff['original_mask']
            grid[idx]=diff['reconstruction']
        assert len(grid)==3360 and hashlib.sha256(bytes(grid)).hexdigest()==info['mask_sha256']
        out[{'october2020':'october','installed':'current'}[info['archive']]]=grid
    return out


def positions(ws,grid):
    # The west path through four slots is a prefix of the east path.
    x=ws^XOR
    state=native.step(x if x<P else x//2)
    draws=0
    west=0
    points={}
    for slot in range(5):
        for _ in range(1000):
            state=native.step(state)
            u=int(state*native.SCALE*70)
            state=native.step(state)
            v=int(state*native.SCALE*48)
            draws+=2
            if u<70 and v<48 and grid[70*v+u]:
                px,py=512*u+17920+48,512*v-7168+64
                points[2*slot]=(px,py)
                if slot<4: points[2*slot+1]=(px-71680,py)
                break
        if slot==3: west=draws
    return points,west,draws


def coupled(grids):
    checks={(r['build'],int(r['seed']),int(r['id'])):(int(r['x']),int(r['y'])) for r in rows}
    jobs=[]
    verified=0
    for build,g in grids.items():
        for ws in WORLDS:
            coords,_,_=positions(ws,g)
            for i,(x,y) in coords.items():
                key=(build,ws,i)
                if key in checks:
                    assert (x,y)==checks[key]
                    verified+=1
                jobs.append((ws,x,y))
    assert verified==108
    pairs=sorted(set(jobs))
    data=json.dumps(dict(triples=pairs)).encode()
    got=subprocess.check_output(['node','scripts/work/W671/port.mjs','triples'],input=data)
    diffs=0
    hits=[]
    for (w,x,y),(s,) in zip(pairs,struct.iter_unpack('<I',got),strict=True):
        t=native.seed_state(w,x,y)
        diffs+=s!=t
        for port,target in [('Telescope',s),('native_port',t)]:
            if target in PRE:
                assert target*pow(A,PRE[target],P)%P==S
                hits.append([w,x,y,port,target,PRE[target]])
    return dict(examples_verified=verified,positions=len(jobs),distinct=len(pairs),
                port_disagreements=diffs,sha256_telescope_u32le=hashlib.sha256(got).hexdigest(),
                hits=hits)


def aliases(grids):
    # At start the placement state equals A * bound(ws XOR salt) mod P.
    # A nonzero target has exactly one bounded predecessor at each offset.
    choices=set(WORLDS)
    tested=0
    hits=[]
    r=S
    for offset in range(10001):
        r=r*INV%P
        inputs=[r]+[v for v in (2*r,2*r+1) if P<=v<=0xffffffff]
        for x in inputs:
            world=x^XOR
            tested+=1
            assert pow(A,offset+1,P)*(x if x<P else x//2)%P==S
            reached={}
            for build,g in grids.items():
                _,west,east=positions(world,g)
                if offset<=east:
                    reached[build]=dict(east_draws=east,west_draws=west,west_also=offset<=west)
            if reached:
                s=native.step(x if x<P else x//2)
                for _ in range(offset): s=native.step(s)
                assert s==S
                hits.append(dict(ws=world,offset=offset,maps=reached,declared=world in choices))
    return dict(world_offset_candidates=tested,hits=hits,
        count_by_map={name:sum(name in x['maps'] for x in hits) for name in grids},
        declared_hits=sum(x['declared'] for x in hits))


if __name__=='__main__':
    start=time.monotonic()
    grids=masks()
    report=dict(coupled=coupled(grids),placement=aliases(grids))
    report.update(elapsed_s=time.monotonic()-start)
    save('placement.json',report)
    print(report['coupled'],len(report['placement']['hits']),report['placement']['count_by_map'],
          report['placement']['declared_hits'],report['elapsed_s'])
