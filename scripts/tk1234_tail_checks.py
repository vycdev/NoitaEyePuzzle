"""Final supplied-naming diagnostic and matched controls; synthetic only."""
from tk1234_controls import *

def main():
    from tk1234_report import report
    clock('final_synthetic_diagnostics',True)
    assert read(R/'NATIVE_ORACLE_parameters_1234.json')['status']=='PASS'
    options=dict(engine='native',engine_binary='generated/tk1234/nativeparam',
                 engine_source='scripts/tk1234_nativeparam.cpp',transport=True)
    left=(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()
    dump('TAIL_PLAN1234',dict(utc=utc(),remaining=left,
        rule='Fresh known-text plus supplied-naming pilot, then balanced four-case diagnostic if two waves fit before closeout. Four fresh source-model nulls follow. These calls never authorize an Eye run.',
        source_seed_offset=34000,pilot_version=43,null_seed_base=1234004034000))
    if left>=1620:
        probe('1b',43,120,**options)
        left=(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()
        cap=min(180,int((left-1380)/2))
        if cap>=60:
            known=panel('1b',cap,'native_param_known',seed_offset=34000,**options)
            if sum(r['success'] for r in known)>=3:
                left=(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()
                if left>=1740:
                    probe('1c',44,120,**options)
                    left=(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()
                    joint_cap=min(120,int((left-1380)/2))
                    if joint_cap>=30:
                        panel('1c',joint_cap,'native_param_joint',seed_offset=35000,**options)
                else:
                    dump('JOINT_PANEL_TIME_LIMIT1234',dict(utc=utc(),remaining=left,
                        required='120-second pilot plus two panel waves and closeout reserve'))
    null_options={k:v for k,v in options.items() if k!='transport'}
    left=(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()
    if left>=1380:
        rows=[]
        for unrelated in (False,True):
            tasks=[]
            for i,lang in enumerate(('EN','FI')):
                seed=1234004034000+200*unrelated+i
                p,a=plant(lang,seed,unrelated=unrelated)
                kind='realizable_unrelated' if unrelated else 'swapnull'
                tag=f'tail_{kind}_{lang}'
                if not unrelated:
                    bad,cert=matched_null(p['ciphertext'],1234004034100+i)
                    cert.update(source_seed=seed,language=lang)
                    dump('NULL_CERT_'+tag,cert);p['ciphertext']=bad
                p.update(null_options)
                if not unrelated:p=transport(p)
                tasks.append((tag,p,60))
            rows.extend(r for o,r in wave(tasks))
        dump('NULLS_tail_1234',dict(utc=utc(),rows=rows,
            scope='Fresh two-language controls using the parameter engine. No owner-gate, readability, population, or family-exclusion credit.'))
    else:
        dump('TAIL_CONTROL_TIME_LIMIT1234',dict(utc=utc(),remaining=left,
            needed='120 seconds plus 1260 seconds reserved for closeout'))
    report('tail_diagnostics');checkpoint('final supplied-naming diagnostic and matched nulls')

if __name__=='__main__':main()
