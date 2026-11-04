"""Pin historical puzzle consumers; replay synthetic controls without Eye access."""
from kt1000_common import *
from kt1000_models import write_table
from kt1000_physical import replay

def parse_input(p):
    v=list(map(float,Path(p).read_text().split()));it=iter(v)
    N,A,B,base,cap,limit,mode,fault,skip=[next(it) for _ in range(9)]
    dom=[]
    for _ in range(4):dom.append([int(next(it)) for _ in range(int(next(it)))])
    q=[int(next(it)) for _ in range(83)];ct=[];crib=[]
    for _ in range(int(B)):
        n,c=int(next(it)),int(next(it));ct.append([int(next(it)) for _ in range(n)]);crib.append([int(next(it)) for _ in range(c)])
    return int(A),ct,crib

def main():
    clock('stage0_before')
    paths=['scripts/a30fn993_engine.cpp','scripts/a30fn993_models.py','scripts/a30fn993_physical.py','scripts/a30fn993_search.py','scripts/a30fn993_setup.py',
        'scripts/fpm991_engine.cpp','scripts/fpm991_models.py','scripts/fpm991_physical.py','scripts/fpm991_search.py','scripts/fpm991_setup.py',
        'scripts/lfn981_engine.cpp','scripts/clrt992_engine.cpp','scripts/efrt959_nulls.py','scripts/efrt959_null_extensions.py',
        'scripts/lfn981_null_kernel.cpp','scripts/lfn981_null_detect.cpp','scripts/c1k1_eye_frame933.py',
        'data/reference_texts/kalevala_manifest.json','data/reference_texts/kalevala_finnish_pg7000.txt','data/reference_texts/kalevala_english_pg5186.txt']
    files={p:dict(sha256=sha(ROOT/p),bytes=(ROOT/p).stat().st_size) for p in paths}
    for x in read(ROOT/'data/reference_texts/kalevala_manifest.json'):assert files[x['path']]['sha256']==x['sha256']
    packet=read(ROOT/'results/a30_free_naming_993_20261104/PINS993.json')['packet_hash_only']
    write(R/'PINS1000.json',dict(start_utc=START.isoformat(),head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),files=files,packet_metadata_only=packet,eye_packet_read=False,eye_packet_hashed=False,workers=1,machine_seconds_cap=12000))
    for A,src in [(30,'scripts/a30fn993_engine.cpp'),(27,'scripts/fpm991_engine.cpp')]:
        subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/src),'-o',str(G/f'engine{A}')],check=True,capture_output=True)
        for model in ['M61_A4','M61_A1']:
            write_table(model,G/'tables'/(model+('' if A==30 else '_A27')+'.actions'),A)
    subprocess.run(['clang++','-O3','-std=c++17','-shared','-fPIC',str(ROOT/'scripts/lfn981_null_kernel.cpp'),str(ROOT/'scripts/lfn981_null_detect.cpp'),'-o',str(G/'null1000.dylib')],check=True,capture_output=True)
    rows=[]
    for A,folder,name in [(30,'a30_free_naming_993_20261104','GATE_M61_A4_p0_m1194'),(27,'free_prior_menu_991_20261104','GATEV2_M61_A4_p0_m0246')]:
        prev=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results')/folder/'generated'
        ip=prev/'inputs'/(name+'.in');old=prev/'outputs'/(name+'.jsonl')
        assert ip.is_file() and old.is_file(),'Historical synthetic replay input missing'
        target=G/'inputs'/f'replay{A}.in';assert not target.exists();target.write_bytes(ip.read_bytes())
        op=G/'outputs'/f'replay{A}.jsonl'
        with target.open() as fi,op.open('w') as fo:
            subprocess.run([str(G/f'engine{A}'),str(G/'tables'/('M61_A4'+(''if A==30 else '_A27')+'.actions'))],stdin=fi,stdout=fo,check=True,timeout=90)
        actual=[json.loads(s) for s in op.read_text().splitlines()];expected=[json.loads(s) for s in old.read_text().splitlines()]
        assert actual[:-1]==expected[:-1]
        fields=['hits','status','exhaustive','words','legal_keywords']
        assert all(actual[-1][f]==expected[-1][f] for f in fields)
        parsedA,ct,crib=parse_input(target);assert parsedA==A;validate_framing(ct)
        for h in actual[:-1]:
            replay('M61_A4',h['w'],h['q'],h['text'],ct,A)
            assert all(b[:len(c)]==c for b,c in zip(h['text'],crib))
        rows.append(dict(A=A,name=name,input_sha256=sha(ip),prior_output_sha256=sha(old),output_sha256=sha(op),verdict=actual[-1],exact_witness_replay=True))
    write(R/'REPLAY1000.json',dict(rows=rows,passed=True,eye_access=False))
    write(R/'BUILD1000.json',dict(binaries={str(p.relative_to(ROOT)):sha(p)for p in [G/'engine27',G/'engine30',G/'null1000.dylib']},tables={str(p.relative_to(ROOT)):sha(p)for p in sorted((G/'tables').glob('*.actions'))}))
    clock('stage0_checkpoint',synthetic_replays=2,passed=True)
if __name__=='__main__':main()
