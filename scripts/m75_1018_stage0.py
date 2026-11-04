"""Authenticate historical puzzle components and exactly replay one English truth."""
from m75_1018_common import *
def main():
    clock('stage0_before');pins={};old=ROOT/'results/relation_forms_1017_20261104';p=read(old/'PINS1017.json')
    def pin(path,expected=None,role='source'):
        path=Path(path);actual=sha(path)
        assert expected is None or actual==expected,(str(path),expected,actual)
        pins[str(path)]=dict(sha256=actual,bytes=path.stat().st_size,role=role)
        return actual
    for n,h in p['files'].items():pin(ROOT/n,h)
    pin(old/'generated/relation_engine',p['consumer_binary_sha256'],'1016/1017 relation consumer')
    shutil.copy2(old/'generated/relation_engine',G/'baseline_relation');(G/'baseline_relation').chmod(0o755)
    for A,h in p['tables'].items():
        src=old/'generated/tables'/f'{A}_M61_A4.actions';pin(src,h,'A4 action table');shutil.copy2(src,G/'tables'/src.name)
    pin(old/'generated/null1017.dylib',p['null_sha256'],'904/759 matched-null binary');shutil.copy2(old/'generated/null1017.dylib',G/'null1018.dylib')
    originals=read(ROOT/'results/natural_redteam_1010_20261104/ORIGINAL_PINS1010.json')
    for v in originals['files']:
        if v['type']=='frozen original menu':continue
        pin(v['path'],v['sha256'],'1010-certified original A4/188 consumer component')
    for n in ['scripts/nr1010_consumer.cpp','scripts/nr1010_solver.py','scripts/fpm991_engine.cpp','scripts/a30fn993_engine.cpp','scripts/rf1017_physical.py','scripts/m74_1012_physical.py','scripts/efrt959_nulls.py','scripts/efrt959_null_extensions.py','scripts/rf1017_nulls.py','scripts/n1x995_cp.py','scripts/n1x995_engine_r2.cpp','scripts/alph969_source.py','scripts/alph969_common.py','results/natural_redteam_1010_20261104/PIPELINE_CERT1010.md']:
        pin(ROOT/n,role='V3 CP-SAT baseline'if n.endswith('_cp.py')else'physical/source/null/certificate pin')
    packet=ROOT/'results/c1k1_eye_run_20261102/generated/EYE_INPUT.json'
    pin(packet,'92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f','933 packet hash only; not parsed')
    write(R/'PINS1018.json',dict(start_utc=START.isoformat(),head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),files=pins,packet_hashed_only=True,eyes_parsed=False))
    name='GATE_A27_p0_m364';ip=old/'generated/inputs'/(name+'.in');op=old/'generated/outputs'/(name+'.jsonl')
    saved=next(r for r in read(old/'generated/GATE_A27_rows.json')if r['name']==name)
    assert sha(ip)==saved['input_sha256']and sha(op)==saved['output_sha256']
    dst=G/'outputs/REPLAY1017.jsonl';shutil.copy2(ip,G/'inputs/REPLAY1017.in')
    with ip.open()as fi,dst.open('w')as fo:
        subprocess.run([str(G/'baseline_relation'),str(G/'tables/27_M61_A4.actions')],stdin=fi,stdout=fo,check=True,timeout=320)
    a=[json.loads(s)for s in op.read_text().splitlines()];b=[json.loads(s)for s in dst.read_text().splitlines()]
    strip=lambda rows:[{k:v for k,v in z.items()if not k.endswith('seconds')}for z in rows]
    assert strip(a)==strip(b),'REPLAY_MISMATCH'
    from m75_1018_physical import encrypt,decode
    vals=list(map(float,ip.read_text().split()));it=iter(vals);N,A,B,base=[int(next(it))for _ in range(4)]
    [next(it)for _ in range(6)]
    for _ in range(4):n=int(next(it));[next(it)for _ in range(n)]
    [next(it)for _ in range(N)];ct=[]
    for _ in range(B):n,c=int(next(it)),int(next(it));ct.append([int(next(it))for _ in range(n)]);[next(it)for _ in range(c)]
    for h in b[:-1]:assert encrypt('M61_A4',h['w'],h['q'],h['text'],A)==ct and decode('M61_A4',h['w'],h['q'],ct,A)==h['text']
    write(R/'REPLAY1018.json',dict(passed=True,name=name,input_sha256=sha(ip),historical_output_sha256=sha(op),output_sha256=sha(dst),exact_nonclock=True,keys=len(b)-1,physical_characters=sum(sum(map(len,h['text']))for h in b[:-1]),gate_credit=False,summary=b[-1]))
    clock('stage0_pins_replay_pass',pins=len(pins))
if __name__=='__main__':main()
