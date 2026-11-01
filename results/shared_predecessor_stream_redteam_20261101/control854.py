"""Serial orchestration, prospective component gates and original-source pins."""
import json,sys,subprocess,hashlib,resource,time,os
from pathlib import Path
from datetime import datetime,timezone
from domain854 import catalogue,census
from common854 import Meter,pack
from check854 import run as arithmetic

ROOT=Path(__file__).resolve().parent
GEN=ROOT/'generated'
REPO=ROOT.parents[1]
PY='/Users/vycdev/eyeloop/venv/bin/python'
BOOT=REPO/'results/prefix_acceptance_normalizer_20261101/boot754.py'
STREAMS=('physical.jsonl','observer.jsonl','decision.json','report.json','parsed.json','consumer.json')

def now(): return datetime.now(timezone.utc).isoformat()
def save(name,x): (ROOT/name).write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def read(name): return json.loads((ROOT/name).read_text())
def stamp(stage):
    utc=now()
    if utc[:19]>'2026-11-01T23:22:47' and stage not in ('delivery',): raise RuntimeError('science deadline; delivery reserve')
    with (ROOT/'CHECKPOINTS.jsonl').open('a') as f: f.write(pack(dict(stage=stage,utc=utc))+'\n')

def pin():
    paths=sorted(p for p in ROOT.iterdir() if p.suffix in ('.py','.md','.json') and p.name not in ('PRECHECK.json','PROVENANCE.json'))
    return {p.name:dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),
      git_blob=subprocess.check_output(['git','hash-object',str(p)],text=True).strip()) for p in paths}

def journal(record):
    with (ROOT/'CHILDREN.jsonl').open('a') as f: f.write(pack(record)+'\n')

def child(label,impl='A',kind='full',mutant='law',probe=False):
    before=resource.getrusage(resource.RUSAGE_CHILDREN); wall=time.monotonic(); utc=now()
    args=[PY,'-I','-S','-B',str(BOOT),str(ROOT/'entry854.py')]
    args+=['probe'] if probe else ['worker',str(GEN/label),impl,kind,mutant]
    p=subprocess.Popen(args,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                       text=True,cwd=REPO,env=os.environ.copy())
    intentional=False; timed_out=False
    try:
        if probe:
            ready=p.stdout.readline()
            if ready.strip()!='owned-interruption-ready': raise RuntimeError('probe entry failed')
            p.terminate(); intentional=True
        stdout,stderr=p.communicate(timeout=35)
    except subprocess.TimeoutExpired:
        timed_out=True; p.terminate()
        try: stdout,stderr=p.communicate(timeout=2)
        except subprocess.TimeoutExpired: p.kill(); stdout,stderr=p.communicate()
    finally:
        if p.poll() is None:
            p.terminate(); p.communicate(timeout=2)
    after=resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu=after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime
    journal(dict(label=label,pid=p.pid,start_utc=utc,end_utc=now(),returncode=p.returncode,
      intentional_interruption=intentional,timeout=timed_out,collected=p.poll() is not None,
      cpu=cpu,wall=time.monotonic()-wall,stderr=stderr,stdout=stdout))
    if timed_out or (p.returncode and not intentional): raise RuntimeError('required child failed: '+label)
    if not probe: return json.loads((GEN/label/'summary.json').read_text())

def seal(labels,name):
    files={}
    for label in labels:
        for leaf in STREAMS+('summary.json',):
            p=GEN/label/leaf
            files[label+'/'+leaf]=dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
    save(name,dict(utc=now(),files=files))

def compare(left,right):
    return {f:(GEN/left/f).read_bytes()==(GEN/right/f).read_bytes() for f in STREAMS}

def prepare():
    stamp('declaration-and-design-precheck')
    c=census(catalogue()); m=Meter(); m.source(catalogue())
    check=arithmetic()
    assert check['pass_all'], 'prospective gate failed; no physics authorized'
    assert (c['base'],c['rows'],c['bodies'],c['events'],c['empty'])==(648,660,672,1862,30)
    save('PRECHECK.json',dict(utc=now(),census=c,arithmetic=check,preparation_meter=dict(m.count),physics_started=False))
    # All source text parsed syntactically; no selector executed.
    import ast
    for p in ROOT.glob('*.py'): ast.parse(p.read_text(),filename=str(p))
    save('SOURCE_PINS.json',dict(utc=now(),sources=pin()))
    print(pack(dict(stage='prepared',pass_all=True,census=c,forecast=check['forecast'])),flush=True)
    stamp('preparation-complete-no-physics')

def pilot():
    stamp('prephysical-authorization')
    pre=arithmetic(); assert pre['pass_all']
    freeze=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    raw=subprocess.check_output(['git','cat-file','commit',freeze],text=True)
    save('FREEZE854.json',dict(commit=freeze,raw_commit=raw,utc=now(),source_pins=read('SOURCE_PINS.json')))
    child('interruption',probe=True)
    plan=read('PLAN854.json'); controls=[]
    for kind in plan['controls']:
        result=child('control-'+kind,kind=kind)
        lawful=kind in ('epsilon','unaryN2','impossibleN1','unchanged','naming','incomplete')
        passed=result['consumer']['accepted']==lawful
        if kind=='incomplete': passed &= result['decision']['verdict']=='INCOMPLETE'
        if kind.startswith('report_'): passed &= result['consumer']['rows_checked']==0
        controls.append(dict(kind=kind,pass_gate=passed,summary=result))
    save('CONTROLS.json',dict(utc=now(),routes=controls,pass_all=all(x['pass_gate'] for x in controls)))
    if not all(x['pass_gate'] for x in controls):
        save('STOP.json',dict(stage='controls',reason='required control failure',main='NOT_RUN'))
        raise RuntimeError('required control failure; no dependent science')
    stamp('controls-complete')
    a=child('coldA','A'); b=child('coldB','B')
    seal(['coldA','coldB'],'COLD_SEAL.json')
    eq=compare('coldA','coldB')
    good=all(eq.values())
    for r in (a,b):
        good &= r['consumer']['accepted'] and all(r['coverage'].values()) and len(r['coverage'])==6
        good &= r['shared_N4_palettes']==[[0,1,2,3],[0,1,2,3]] and all(r['relation_checks'].values())
        good &= r['consumer']['rows_checked']==660 and r['consumer']['checks']==6720
    save('COLD.json',dict(utc=now(),equal=eq,pass_all=bool(good),A=a,B=b))
    if not good:
        save('STOP.json',dict(stage='cold',reason='required full-domain cold failure',main='NOT_RUN'))
        raise RuntimeError('required cold failure; no repair')
    stamp('cold-complete')
    mutants=[]
    for kind in ('minimum','shift'):
        r=child(kind,'A','full',kind)
        passed=(r['census']['rows']==660 and r['consumer']['rows_checked']==660
          and r['consumer']['checks']==6720 and r['consumer']['report_integrity']
          and not r['consumer']['law_ok'] and r['base_bad']>0 and r['base_good']>0
          and r['diagnostics']['rule']>0 and r['diagnostics']['doubles' if kind=='minimum' else 'source']>0)
        mutants.append(dict(kind=kind,pass_gate=passed,summary=r))
    seal(['minimum','shift'],'MUTANT_SEAL.json')
    save('MUTANTS.json',dict(utc=now(),routes=mutants,pass_all=all(x['pass_gate'] for x in mutants)))
    if not all(x['pass_gate'] for x in mutants):
        save('STOP.json',dict(stage='mutants',reason='required full physical mutant failure',main='NOT_RUN'))
        raise RuntimeError('required mutant failure; no repair')
    stamp('full-pilot-complete')
    print(pack(dict(stage='pilot',pass_all=True,controls=len(controls),mutants=[r['summary']['diagnostics'] for r in mutants])))

def main():
    stamp('postpilot-authorization')
    assert read('CONTROLS.json')['pass_all'] and read('COLD.json')['pass_all'] and read('MUTANTS.json')['pass_all']
    spent={k:0 for k in read('PLAN854.json')['ceilings']}
    for label in ('coldA','coldB','minimum','shift'):
        r=json.loads((GEN/label/'summary.json').read_text())
        for k,v in r['meter'].items():
            if k in spent: spent[k]+=v
        spent['row_visits']+=12*660; spent['cpu']+=25
    # Also charge all performed control bodies, setup revisits and child CPU;
    # fixed provision remains on TOP, preserving the stronger sufficient bound.
    for route in read('CONTROLS.json')['routes']:
        for k,v in route['summary']['meter'].items():
            if k in spent: spent[k]+=v
    for k,v in read('PRECHECK.json')['preparation_meter'].items():
        if k in spent: spent[k]+=v
    budget=arithmetic(spent)
    save('POSTPILOT_AUTHORIZATION.json',dict(utc=now(),spent=spent,arithmetic=budget))
    assert budget['pass_all'], 'required postpilot joint bound failed; main NOT_RUN'
    for label in ('mainA','mainB'): assert not (GEN/label).exists(), 'main storage must be absent'
    a=child('mainA','A'); b=child('mainB','B')
    seal(['mainA','mainB'],'MAIN_SEAL.json')
    eq=compare('mainA','mainB'); cold=compare('coldA','mainA')
    passed=all(eq.values()) and all(cold.values()) and a['consumer']['accepted'] and b['consumer']['accepted']
    save('MAIN.json',dict(utc=now(),equal=eq,cold_equal=cold,pass_all=passed,A=a,B=b))
    if not passed: raise RuntimeError('main required gate failed; outputs preserved')
    stamp('all-own-scientific-streams-sealed')
    print(pack(dict(stage='main',pass_all=True,equal=eq)),flush=True)

def dispatch(stage):
    {'prepare':prepare,'pilot':pilot,'main':main}[stage]()
