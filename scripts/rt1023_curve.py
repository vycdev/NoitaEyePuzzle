from rt1023_common import *
from rt1023_run import serialize

def curve_run(name,d):
    inp=GEN/'inputs'/f'{name}.in';out=GEN/'outputs'/f'{name}.jsonl';assert not out.exists()
    inp.write_text(serialize(d,cap=300,limit=0,mode=3));start=time.monotonic()
    with inp.open() as f,out.open('w') as o:
        p=subprocess.run([str(GEN/'curve')],stdin=f,stdout=o,stderr=subprocess.PIPE,timeout=330,env=os.environ)
    assert p.returncode==0,p.stderr.decode()
    summary=json.loads(out.read_text());rec={'name':name,'input':pin(inp),'output':pin(out),'wall_seconds':time.monotonic()-start,**summary}
    with (GEN/'CALLS1023.jsonl').open('a') as f:f.write(json.dumps(rec)+'\n')
    write(GEN/f'SEAL_{name}.json',rec)
    counts=summary['legal_keywords_by_uniform_prefix']
    assert all(x>=y for x,y in zip(counts,counts[1:])),('nonmonotone forced closure',counts)
    return counts,rec

if __name__=='__main__':
    from rt1023_recount_parser import parse_ours
    from rt1023_eye import root_python
    import itertools
    checkpoint('curve_synthetic_controls_start')
    assert (OUT/'FRESH_OUTPUT_SEAL1023.json').exists()
    subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/rt1023_curve.cpp'),'-o',str(GEN/'curve')],check=True)
    rows=[]
    for i in range(12):
        original=read(GEN/f'SEAL_tiny_{i:02}.json');d=parse_ours(original['input']['path'])
        counts,rec=curve_run(f'curve_control_{i:02}',d)
        expected=[]
        for length in range(25):
            relaxed={**d,'cr':[b[:length] for b in d['cr']]}
            expected.append(sum(root_python(relaxed,x,k)['legal'] for x,k in itertools.product(range(2),repeat=2)))
        assert counts==expected,('FAILED_CONTROL_curve',i,counts,expected)
        rows.append({'case':i,'agrees':True,'curve':counts,'call':rec})
    write(OUT/'CURVE_CONTROLS1023.json',{'status':'PASS','cases':12,'comparisons':300,'physical_position_oracle':True,'records':rows})
    write(OUT/'EYE_CURVE_FREEZE1023.json',{'status':'FROZEN_BEFORE_EYE_ACCESS','source':pin(ROOT/'scripts/rt1023_curve.cpp'),'engine_source':pin(ROOT/'scripts/rt1023_engine.cpp'),'binary':pin(GEN/'curve'),'controls':pin(OUT/'CURVE_CONTROLS1023.json'),'scope':'same340frozenentries; uniform caps0..24; full-ciphertext deterministic propagation only, no branching or language; no model/framing/menu change','definition':'an entry survives at capL if at least one keyword is not contradicted by full-ciphertext forced propagation; this is root survival, not proof of a complete key','prefix_only_companion':'retain exact existence of a partial naming for prefix equations alone as a separate weaker diagnostic'})
    checkpoint('curve_synthetic_controls_complete',cases=12,prefix_comparisons=300)
