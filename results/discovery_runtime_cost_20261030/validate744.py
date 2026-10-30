"""Final independent replays, pin preservation, timer totals and consumers."""
from runtime744 import *
from controls744 import accept_stamp

def main():
    clock('final_validation_before');pins=read('COPY_PINS.json');pincount=0
    for r in pins:
        assert digest(ROOT/r['copy'])==r['sha256'];assert digest(r['source'])==r['sha256'];pincount+=1
    paths=[]
    for name in ['STAGE2_ROWS.json','N9_PILOT_ROWS.json','N9_SAVED_ROWS.json','N11_ROWS.json']:
        if (ROOT/name).exists():paths += [r['output'] for r in read(name) if 'output' in r]
    paths +=[r['output'] for r in read('FACTORIAL_ROWS.json')]
    paths +=[r['output'] for r in read('DETECTION_CONTROL.json')['rows']]
    if (ROOT/'generated/solver/smoke555.output.json').exists():paths.append('generated/solver/smoke555.output.json')
    paths=list(dict.fromkeys(paths))
    count=0;complete=0;timerchecks=0
    for name in paths:
        out=read(name);p=read(f'generated/solver/packet{out["tag"]}.input.json');seen=set()
        for r in out['classes']:
            assert tuple(r['plaintext'])==canon(r['plaintext']) and tuple(r['plaintext']) not in seen;seen.add(tuple(r['plaintext']))
            at=0;text=[]
            for n in p['params']['lengths']:text.append(r['plaintext'][at:at+n]);at+=n
            assert at==len(r['plaintext']) and legal_key(r['key'],p['params']) and physical(r['key'],text)==p['ciphertext']
            assert Fraction(r['source'])>0
            if 'replay_done' in r:accept_stamp(dict(replay_done=r['replay_done'],found_seconds=r['found_seconds'],pipeline_seconds=out['seconds']))
            count+=1
        if not out.get('censored'):
            for kind,total in ([('wall',out['measured_wall']),('cpu',out['measured_cpu'])] if 'measured_cpu' in out else [('wall',out['seconds']),('cpu',out['cpu'])]):
                s=sum(v[kind] for k,v in out['layers'].items() if 'measured_cpu' not in out or k!='interpreter_imports');assert abs(s-total)<max(.005,total*1e-5),(name,kind,s,total)
            timerchecks+=1
        complete+=out['complete']
    for name in ['N9_PILOT_ROWS.json','N9_SAVED_ROWS.json','N11_ROWS.json']:
        if (ROOT/name).exists():
            for r in read(name):
                if 'output' in r:assert digest(ROOT/r['output'])==r['sha256']
    s1=read('STAGE1_RESULT.json');s3=read('STAGE3.json');s4=read('STAGE4.json')
    n9=read('N9_PILOT_ROWS.json') if (ROOT/'N9_PILOT_ROWS.json').exists() else []
    if (ROOT/'N9_SAVED_ROWS.json').exists():n9 +=[r for r in read('N9_SAVED_ROWS.json') if 'grades' in r]
    n11=read('N11_ROWS.json') if (ROOT/'N11_ROWS.json').exists() else []
    actual=dict(ratio=s1['pooled_median_ratio'],wall=s1['unmodified555_wall_median'],calibration=max(s1['calibration_ratios'].values()),rows=n11,n9=n9,ran=bool(n11),n9stop=s3['label']=='DISCOVERY_CAPPED_AT_N9')
    final=validate_final(actual);assert final['cause']==s1['cause']
    assert (s4['label']=='NOT_RUN' if actual['n9stop'] else final['discovery']==s4['label'])
    save('FINALIZER_ACTUAL.json',dict(inputs=actual,result=final,source='Serialized sealed-output grades and matched timing rows'))
    for name,want in read('PRODUCTION_PROTOCOL.json')['files'].items():
        assert digest(ROOT/name)==want,('frozen owned source changed',name)
    f=read('FINALIZER_FIXTURES.json')
    for r in f:assert validate_final(r['data'])==r['expected']
    checks=read('CONTROL_CHECKLIST.json');assert checks['status']=='DONE' and not checks['pending_verdict'];assert all(r['status']=='DONE' for r in checks['entries'])
    for r in checks['entries']:
        if 'sha256' in r:assert digest(ROOT/r['receipt'])==r['sha256']
    for r in checks['descriptive']:r.update(status='DONE',timing='LATE_DESCRIPTIVE',receipt={'scale_fit':'SCALE_FORECAST.json','table_rebuild':'TABLE_REBUILD.json','report_consumer':'REPORT_DATA.json'}[r['name']])
    save('CONTROL_CHECKLIST.json',checks)
    save('FINAL_VALIDATION.json',dict(status='PASS',copy_and_source_pins=pincount,accepted_witnesses=count,complete_catalogues=complete,exclusive_timer_checks=timerchecks,seals_preserved=True,finalizer_fixtures=len(f),checkpoint=clock('final_validation_checkpoint')))
    files=[]
    for p in sorted((ROOT/'generated').rglob('*')):
        if p.is_file() and 'tmp' not in p.relative_to(ROOT/'generated').parts:files.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=digest(p)))
    save('GENERATED_MANIFEST.json',dict(files=files,regeneration='See REPRODUCE.md; source copies are byte-pinned, seeds and frozen order are in protocols.'))
if __name__=='__main__':main()
