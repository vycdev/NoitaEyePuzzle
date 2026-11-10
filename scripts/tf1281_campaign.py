"""Pinned, checkpointed development of conditional Noita suffix completion."""
from tf1281_common import *

def setup():
    clock('stage0_pins',True)
    commits={v:subprocess.check_output(['git','rev-parse',v]).decode().strip()
             for v in ('6c440be67','7d20f7b8d')}
    pins=[]
    for name,commit in commits.items():
        old=read(ROOT/'results/tcrows_1278_20261110/PINS.json')['pins']
        paths=[v['path'] for v in old]
        if name=='6c440be67':paths += [str(v.relative_to(ROOT)) for v in (ROOT/'scripts').glob('tr1278_*.py')]
        for path in dict.fromkeys(paths):
            item=pin(ROOT/path)
            assert sha(subprocess.check_output(['git','show',commit+':'+path]))==item['sha256'],('PIN_DRIFT',name,path)
            pins.append(dict(commit=commit,**item))
    # Read only the certified input and key, without importing old runtimes.
    p=read(ROOT/'generated/pf1275/inputs/dev_FI.json');prefix=truncated(p)
    key=read(ROOT/'generated/pf1275/outputs/dev_FI.json.prefix.json')['keys'][0]
    assert prefix==read(ROOT/'generated/tr1278/inputs/dev_FI_prefix.json')
    assert key==read(ROOT/'generated/tr1278/inputs/dev_FI_prefix_key.json')
    model.verify(prefix,key)
    assert list(map(len,prefix['crib']))==[73,76,87,75,102,92,88,89,84]
    assert len(prefix['copies'])==360
    write(G/'inputs/dev_FI_prefix.json',prefix);write(G/'inputs/dev_FI_prefix_key.json',key)
    import importlib.metadata as md
    dump('PINS',dict(utc=utc(),start=START,commits=commits,pins=pins,
         certificate=pin(G/'inputs/dev_FI_prefix_key.json'),prefix=pin(G/'inputs/dev_FI_prefix.json'),
         versions={v:md.version(v) for v in ('python-sat','numpy')},python=sys.version,
         runtime_correction='Shell has no python command; use the explicitly supplied venv interpreter.',
         owners=['scripts/tf1281_*.py','generated/tf1281/','results/tcfix_1281_20261110/',
                 'notes/TCFIX_20261110.md','notes/pending/step1281_IDEAS_ROWS.md'],no_eye=True))
    checkpoint('PINS',status='PASS')

def controls():
    clock('stage0_controls',True)
    assert clock('stage0_remaining')<1200-180,'STAGE0_20MIN_CAP'
    dump('CONTROLS_CODE',dict(utc=utc(),files=[pin(v) for v in sorted((ROOT/'scripts').glob('tf1281_*.py'))]))
    out,call=launch('stage0_controls',dict(cap=180),mode='checks')
    dump('STAGE0',dict(utc=utc(),result=out,call=call));checkpoint('STAGE0',status=out['status'])
    assert out['status']=='PASS','STOP_ON_FAILED_STAGE0'

def stage1():
    clock('stage1_fi',True);assert read(R/'STAGE0.json')['result']['status']=='PASS'
    p=read(ROOT/'generated/pf1275/inputs/dev_FI.json')
    prefix=read(G/'inputs/dev_FI_prefix.json');key=read(G/'inputs/dev_FI_prefix_key.json')
    rows=queried_rows(prefix,key)
    facts={str(j):{str(r):key['T'][j][r] for r in rr} for j,rr in rows.items()}
    p.update(cap=900,witness_rows=facts,phase_key=key,max_texts=20)
    dump('FREEZE_FI',dict(utc=utc(),before_solve=True,cap=900,witnessed_rows=sum(map(len,rows.values())),
         counts_by_letter={str(j):len(rr) for j,rr in rows.items()},max_distinct_suffix_texts=20,
         known_characters=766,known_letters_hard=True,witness_rows_proved_forced=False,
         selection='First physical full certificate; seal all outputs before grading.',
         release='Native UNSAT core; at most16 bounded deletion tests; release every row in the smallest certified core found. No minimum-core proof. Never release on enumeration exhaustion.',
         code=[pin(v) for v in sorted((ROOT/'scripts').glob('tf1281_*.py'))]))
    out,call=launch('dev_FI_completion',p,mode='complete')
    files=[pin(v) for v in sorted((G/'outputs').glob('dev_FI_completion*')) if v.is_file()]
    dump('SEAL_FI',dict(utc=utc(),before_answer_read=True,files=files,call=call,
         selected_index=0 if out.get('keys') else None))
    answer=read(ROOT/'generated/pt1270/answers/pilot_FI.json');model.verify(p,answer)
    grades=[]
    for i,k in enumerate(out.get('keys',[])):
        model.verify(p,k)
        differences=[[b,t,answer['plaintext'][b][t],v] for b,row in enumerate(k['plaintext'])
                     for t,v in enumerate(row) if v!=answer['plaintext'][b][t]]
        grades.append(dict(index=i,correct=1027-len(differences),characters=1027,residuals=differences,
             reencryption_exact=True,equivalence_certified=True,alternative_key_certificate=pin(G/'outputs/dev_FI_completion.json'),
             passes=len(differences)<=20))
    passed=bool(grades and grades[0]['passes'])
    dump('DEV_FI',dict(utc=utc(),status=out['status'],passes=passed,selected=grades[:1],
         alternative_grades=grades[1:],call=call,witnessed_rows=out.get('witnessed_rows',sum(map(len,rows.values()))),
         released_rows=out.get('released_rows'),kept_rows=out.get('kept_rows'),solve_calls=out.get('solve_calls'),
         distinct_suffix_texts=out.get('distinct_suffix_texts',0),enumeration_exhausted=out.get('enumeration_exhausted',False),
         reason=out.get('reason'),progress=out.get('progress'),stats=out.get('stats')))
    checkpoint('STAGE1',status='PASS' if passed else 'STOP_FI_FAILED',passes=passed)
    return passed

if __name__=='__main__':
    {'setup':setup,'controls':controls,'fi':stage1}[sys.argv[1]]()
