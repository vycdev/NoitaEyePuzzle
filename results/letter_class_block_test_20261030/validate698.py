from common698 import *
from check698 import certify,passage_certificate,literal_mi
from final698 import finalize
from physical698 import check_original,verify_null
from run698 import read_packets,make_jobs

def main():
    clock('validation_before');stage='main' if (G/'main_ROWS.json').exists() else 'pilot'
    rows=json.loads((G/f'{stage}_ROWS.json').read_text());by={(r['block'],r['id']):r for r in rows}
    blocks=sorted({r['block'] for r in rows});balanced=blocks[:16]
    chosen=[];originals=0;characters=0;nulls=0;certificates=0;original=None
    for q in read_packets(G/f'{stage}_packets.jsonl'):
        r=by[q['block'],q['id']]
        if q['id']=='DP24':original=q
        if q.get('FAIL'):continue
        if q['id']=='DP24_NULL':verify_null(original,q);nulls+=1
        else:characters+=check_original(q);originals+=1
        assert digest(q['S'])==r['output_sha256']
        certify(q['S'],q['H'],r['x']);certify(q['S'],q['H'],r['x32'],(32,)*5,False)
        passage_certificate(q['H'],r['x']['selected'],r['q']['restricted']['partition'],(24,24,24,11))
        for name in ('restricted','unrestricted'):assert abs(literal_mi(q['S'],r['q'][name]['partition'])-r['q'][name]['value'])<1e-10
        certificates+=1
        if q['block'] in balanced:chosen.append(q)
    save(G/'independent_detector_input.json',[dict(S=q['S']) for q in chosen])
    node(P/'discover646.cjs',G/'independent_detector_input.json',G/'independent_detector_output.json')
    found=json.loads((G/'independent_detector_output.json').read_text())
    assert len(found)==len(chosen)
    for q,d in zip(chosen,found):assert d['H']==q['H'],(q['block'],q['id'])
    # Truly regenerate fresh prototypes from trial seeds, not copied keys.
    jobs,protos=make_jobs(stage,len(blocks));regen_blocks=blocks[:8]
    oldprotos=json.loads((G/f'{stage}_prototypes.json').read_text())
    for b in regen_blocks:assert digest(protos[str(b)])==digest(oldprotos[str(b)]),b
    dst=G/'seed_regeneration';dst.mkdir(exist_ok=False)
    save(dst/'jobs.json',[j for j in jobs if j['block'] in regen_blocks]);save(dst/'prototypes.json',{str(b):protos[str(b)] for b in regen_blocks})
    os.environ['RESEARCH_DEADLINE']=str(DEADLINE-1200)
    node(P/'worker698.cjs',dst/'jobs.json',dst/'prototypes.json',dst/'packets.jsonl')
    old={(q['block'],q['id']):digest(q) for q in read_packets(G/f'{stage}_packets.jsonl') if q['block'] in regen_blocks}
    regenerated=list(read_packets(dst/'packets.jsonl'))
    assert len(regenerated)==len(old)
    for q in regenerated:assert digest(q)==old[q['block'],q['id']],(q['block'],q['id'])
    report=json.loads((P/'FINAL'/'REPORT.json').read_text());out=G/'canonical_empty_rebuild'
    assert not out.exists();rebuilt=finalize(rows,out,power=report['power_gate'],metadata=report['metadata'])
    for name in ('REPORT.json','REPORT.md','REPORT.html'):assert (out/name).read_bytes()==(P/'FINAL'/name).read_bytes(),name
    # The frozen statistics/finalizer may not have changed after the seal.
    sealed=json.loads((P/'PRE_PILOT_SEAL.json').read_text())
    for path,h in sealed['files'].items():assert sha(ROOT/path)==h,path
    # Authenticate every actual external read against the exact pinned closure.
    allow={str((ROOT/r['path']).resolve()):r['sha256'] for r in json.loads((P/'AUTHENTICATED_CLOSURE.json').read_text())['files']}
    paths=set()
    for io in (G/f'{stage}_packets.jsonl.IO.json',dst/'packets.jsonl.IO.json'):
        for s in json.loads(io.read_text()):
            p=pathlib.Path(s);assert '/scratch/' not in s and '/data/derived/' not in s and 'EYE' not in p.name
            if p.is_relative_to(P):continue
            assert s in allow and sha(p)==allow[s],s;paths.add(s)
    save(P/'VALIDATION.json',dict(status='PASS',cohort=stage,originals=originals,physical_characters=characters,nulls=nulls,all_partition_and_MI_certificates=certificates,independent_detector_blocks=len(balanced),independent_detector_carriers=len(chosen),separately_checked_X_carriers=len(chosen),regenerated_balanced_blocks=len(regen_blocks),regenerated_carriers=len(regenerated),fresh_prototype_regeneration=True,canonical_empty_rebuild=True,canonical_table_sha256=sha(out/'REPORT.json'),pre_pilot_pins_unchanged=True,authenticated_external_paths=len(paths)))
    clock('validation_checkpoint')

if __name__=='__main__':
    try:main()
    except Exception as e:
        import traceback
        save(P/'FAILED_CONTROL.json',dict(verdict='FAILED_CONTROL',error=repr(e),traceback=traceback.format_exc(),reason='Second logic/execution failure; no repair allowed'))
        raise
