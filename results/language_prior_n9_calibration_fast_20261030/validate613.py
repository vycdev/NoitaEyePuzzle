"""Binding catalogue equality and mutation controls against manifest-pinned547."""
from common import *
import collections,copy,statistics,subprocess
OLD=REPO/'results/language_prior_n9_calibration_20261030'

def canonical_tsv(path):
    table=collections.defaultdict(collections.Counter)
    for line in path.read_text().splitlines():
        state,text,count,*_=line.split('\t');table[text][str(int(state))]+=int(count)
    return json.dumps({k:dict(sorted(v.items())) for k,v in sorted(table.items())},sort_keys=True,separators=(',',':'))

def canonical_cat(path):
    cat=json.loads(path.read_text())
    return json.dumps({''.join(map(str,r['plaintext'])):{str(k):int(v) for k,v in r['coefficients'].items()} for r in cat['classes']},sort_keys=True,separators=(',',':'))

def verify_old(path):
    manifest=json.loads((OLD/'GENERATED_MANIFEST.json').read_text())
    record=next(x for x in manifest['files'] if x['path']==str(path.relative_to(OLD)))
    assert path.stat().st_size==record['bytes'] and digest(path)==record['sha256']

def invoke(binary,inp,output):
    before=time.monotonic()
    p=subprocess.run([str(binary),str(inp),str(output)],capture_output=True,text=True,check=True,timeout=max(1,clock('equality_packet_before')['remaining_seconds']-1800))
    stats=json.loads(p.stderr);assert not stats.get('capped',False)
    return stats,time.monotonic()-before

def main():
    clock('equality_stage_before');equality=[];speeds=[]
    selection=json.loads((OLD/'STAGE2_SELECTION.json').read_text());tied=selection['selected']
    untied=[c['stem'] for c in selection['candidates'] if c['complete'] and c['stem'] not in tied]
    names=['oracle518900000_N9','oracle518900001_N9']+tied+untied[:8]
    assert len(names)==18 and len(tied)==8
    for stem in names:
        clock('equality_'+stem+'_before')
        inp=OLD/f'generated/solver/{stem}.native';cat=OLD/f'generated/solver/{stem}.catalogue.json';tsv=OLD/f'generated/solver/{stem}.tsv'
        for path in [inp,cat,tsv]:verify_old(path)
        expected=canonical_cat(cat);assert canonical_tsv(tsv)==expected
        target=ROOT/f'generated/equality/{stem}.tsv';target.parent.mkdir(exist_ok=True)
        stats,wall=invoke(ROOT/'generated/enumerate_fast613',inp,target)
        actual=canonical_tsv(target)
        row=dict(stem=stem,equal=actual==expected,classes=len(json.loads(expected)),canonical_sha256=hashlib.sha256(actual.encode()).hexdigest(),expected_sha256=hashlib.sha256(expected.encode()).hexdigest(),stats=stats,wall_seconds=wall,historical_seconds=json.loads(cat.read_text())['stats']['seconds'])
        equality.append(row);save('EQUALITY_PROGRESS.json',dict(rows=equality))
        assert actual==expected,('binding_equality_mismatch',stem)
        if stem.startswith('oracle'):
            scat=target.with_suffix('.scatter.tsv');ss,sw=invoke(ROOT/'generated/scatter547',inp,scat)
            assert canonical_tsv(scat)==expected
            row['independent_scatter']=dict(equal=True,stats=ss,seconds=sw,sha256=digest(scat))
        else:speeds.append(wall)
        print(json.dumps({k:v for k,v in row.items() if k not in ('stats','independent_scatter')}),flush=True)
        save('EQUALITY_PROGRESS.json',dict(rows=equality,checkpoint=clock('equality_packet_checkpoint')))
    clean=json.loads(canonical_tsv(ROOT/f'generated/equality/{names[0]}.tsv'))
    missing=copy.deepcopy(clean);missing.pop(next(iter(missing)))
    changed=copy.deepcopy(clean);v=next(iter(changed.values()));v[next(iter(v))]+=1
    assert json.dumps(missing,sort_keys=True,separators=(',',':'))!=json.dumps(clean,sort_keys=True,separators=(',',':'))
    assert json.dumps(changed,sort_keys=True,separators=(',',':'))!=json.dumps(clean,sort_keys=True,separators=(',',':'))
    save('EQUALITY.json',dict(status='PASS',rows=equality,oracle_classes=sum(r['classes'] for r in equality[:2]),saved_packets=len(names)-2,all8_tied_included=True,comparison='Full canonicalJSON class sets and integer coefficient counts; witness identity not required',mutations=dict(dropped_class_detected=True,altered_coefficient_detected=True),repairs_used=0,checkpoint=clock('equality_checkpoint')))
    T=statistics.median(speeds);stamp=clock('speed_before');R=stamp['remaining_seconds']-1800
    save('SPEED.json',dict(status='PASS' if 22*3*T<=R else 'NO_SPEEDUP',T_median_seconds=T,packets=len(speeds),times=speeds,old_median_seconds=statistics.median(r['historical_seconds'] for r in equality[2:]),speedup=statistics.median(r['historical_seconds'] for r in equality[2:])/T,remaining_minus_reserve_seconds=R,required_seconds=22*3*T,checkpoint=clock('enumerator_stage_checkpoint')))
    print(json.dumps(read('SPEED.json')),flush=True)
if __name__=='__main__':main()
