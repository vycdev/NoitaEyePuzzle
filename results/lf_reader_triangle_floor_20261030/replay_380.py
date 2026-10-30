"""Rebuild scientific outputs in a new ignored directory without historical writes."""
from common_380 import *
import shutil
import anatomy_380 as A
import summarize_380 as S

def main():
    priority();clock('before clean complete replay')
    tag=sys.argv[1] if len(sys.argv)>1 else 'clean_replay'
    assert tag.replace('_','').isalnum()
    dest=GEN/tag;dest.mkdir(exist_ok=False)
    trials=read(OLD/'MAIN_PROTOCOL.json')['trials']
    jobs=[dict(id=a,trial=t,stage='main',control=False,make_null=True) for t in trials for a in ('LF4','K0')]
    (dest/'jobs.json').write_text(json.dumps(jobs)+'\n')
    run_node('worker_380.cjs',[dest/'jobs.json',dest/'main_packets.jsonl',time.time()+2400],dest/'regeneration.log')
    result=A.analyze(dest)
    assert result==read(OUT/'ANATOMY.json')
    comparisons=[]
    for name in ('main_packets.jsonl','scores.jsonl','triangle_audits.jsonl','conflicts.jsonl','paired.csv','anatomy.json'):
        assert (dest/name).read_bytes()==(GEN/name).read_bytes(),name
        comparisons.append(dict(name=name,sha256=pin(dest/name)['sha256'],identical=True))
    S.OUT=dest
    def save_replay(name,x):(dest/name).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
    S.save=save_replay
    qs,ss,aa=rows(dest/'main_packets.jsonl'),rows(dest/'scores.jsonl'),rows(dest/'triangle_audits.jsonl')
    S.controls(qs,ss);S.nulls(qs);S.bootstrap(ss,aa)
    save_replay('ANATOMY.json',result)
    # Only ROOT's location is adapted for a fresh empty directory; scientific toy code is identical.
    source=(OUT/'toy_380.cjs').read_text().replace("const ROOT=path.resolve(__dirname,'../..');",'const ROOT='+json.dumps(str(ROOT))+';')
    (dest/'toy_380.cjs').write_text(source)
    run_node(str(dest/'toy_380.cjs'),[],dest/'toy.log',timeout=1200)
    source=(OUT/'geometric_toys_380.cjs').read_text().replace("ROOT=path.resolve(__dirname,'../..');",'ROOT='+json.dumps(str(ROOT))+';')
    (dest/'geometric_toys_380.cjs').write_text(source)
    run_node(str(dest/'geometric_toys_380.cjs'),[],dest/'geometric_toys.log',timeout=1200)
    for name in ('CONTROLS.json','NULL_PROVENANCE.json','BOOTSTRAP.json','SUPPORT_ANATOMY.json','TOY.json','GEOMETRIC_TOYS.json'):
        assert (dest/name).read_bytes()==(OUT/name).read_bytes(),name
        comparisons.append(dict(name=name,sha256=pin(dest/name)['sha256'],identical=True))
    text=S.render();assert text==(ROOT/'notes/LF_READER_TRIANGLE_FLOOR_20261030.md').read_text()
    (dest/'report.md').write_text(text)
    for receipt in ('ANATOMY_FREEZE.json','THEORY_FREEZE.json','GEOMETRIC_TOY_FREEZE.json'):
        z=read(OUT/receipt)
        pins=z.get('pins',[])
        if 'code' in z:pins.append(z['code'])
        if 'claim_unchanged' in z:pins.append(z['claim_unchanged'])
        for p in pins:assert pin(p['path'])==p,p['path']
    save('REPLAY.json',dict(status='PASS',directory=str(dest.relative_to(ROOT)),comparisons=comparisons,report_byte_identical=True,all_scientific_outputs_regenerated=True,closed_historical_inputs_unchanged=True,toy_path_adaptation_only=True))
    clock('clean complete replay checkpoint')

if __name__=='__main__':main()
