"""Frozen endpoint-only padding gate, independent of coordinate square keys."""
import hashlib
import importlib.util
import itertools
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
PERMS=list(itertools.permutations(range(3)))
MODES=[('omit','forward'),('omit','reverse'),('include','forward')]
NAMES=['east1','west1','east2','west2','east3','west3','east4','west4']
LENGTHS=[98,102,117,101,136,123,118,119]
CONTROL=ROOT/'results/terminal_coordinate_padding_v1/synthetic_control_attempt3.py'

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def now(): return datetime.now(timezone.utc).isoformat()
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def save(name,value):
    with (OUT/name).open('x',encoding='utf-8',newline='\n') as f:
        json.dump(value,f,indent=2)
        f.write('\n')
def digits(value): return [value//25,(value//5)%5,value%5]

def check(bodies, names, modes=MODES):
    result=[]
    for filler in range(5):
        for perm in PERMS:
            for marker,direction in modes:
                if marker=='include' and direction=='reverse':
                    raise ValueError('Initial marker values unavailable')
                checks=[]
                for name,body in zip(names,bodies):
                    if (len(body)+int(marker=='include'))%2==0: continue
                    boundary=body[-1] if direction=='forward' else body[0]
                    selected=2 if direction=='forward' else 0
                    endpoint=digits(boundary)[perm.index(selected)]
                    checks.append({'body':name,'endpoint':endpoint,'matches':endpoint==filler})
                if not checks: raise ValueError('No odd body; vacuous test')
                result.append({'filler':filler,'perm':list(perm),'marker':marker,
                    'direction':direction,'odd_body_endpoints':checks,
                    'compatible':all(c['matches'] for c in checks)})
    return result

def controls():
    started=read(ROOT/'results/terminal_coordinate_padding_v1/STARTED_attempt3.json')
    if sha(CONTROL)!=started['source_sha256']: raise ValueError('Producer control source changed')
    save('CONTROLS_STARTED.json',{'utc':now(),'source_sha256':sha(Path(__file__)),
        'producer_sha256':sha(CONTROL),
        'menu':'Independent endpoint-index formula versus literal full unperm/reverse over all90 observable cases for producer positive and negative fixtures; exhaustive final-index cases for all125 triples and6perms. Controls only, no actual input.'})
    save('CONTROLS_EXECUTION.json',{'utc':now()})
    spec=importlib.util.spec_from_file_location('terminal_controls',CONTROL)
    producer=importlib.util.module_from_spec(spec);spec.loader.exec_module(producer)
    compared=0
    for value in range(125):
        for perm in PERMS:
            inv=producer.unperm(digits(value),perm)
            if inv[-1]!=digits(value)[perm.index(2)] or inv[0]!=digits(value)[perm.index(0)]:
                raise ValueError('Endpoint conversion')
            compared+=1
    rows=[]
    for variant in ['positive','negative']:
        units=[1,2,4,5,7,8];seeds=[0,1,2,3,4,0];perm=PERMS[4]
        fillers=[4]*6 if variant=='positive' else [0,1,2,3,4,0]
        bodies=[producer.encode([(seed+j)%5 for j in range(2*m)],filler,perm)
                for m,seed,filler in zip(units,seeds,fillers)]
        markers=[(i%5,)*3 for i in range(6)]
        canonical=[[25*a+5*b+c for a,b,c in body] for body in bodies]
        got=check(canonical,list('ABCDEF'))
        all_expected=producer.menu_passes(bodies,markers)
        expected={(r['filler'],tuple(r['perm']),'include' if r['include_marker_count'] else 'omit',r['direction'])
            for r in all_expected if not(r['include_marker_count'] and r['direction']=='reverse')}
        for r in got:
            if r['compatible']!=((r['filler'],tuple(r['perm']),r['marker'],r['direction']) in expected):
                raise ValueError('Synthetic menu mismatch')
        if variant=='positive' and (4,PERMS[4],'omit','forward') not in expected: raise ValueError('Lost plant')
        if variant=='negative' and expected: raise ValueError('Negative survived')
        rows.append({'variant':variant,'settings_compared':len(got),'survivors':sum(r['compatible'] for r in got)})
    save('CONTROLS_RESULT.json',{'status':'PASS','source_sha256':sha(Path(__file__)),
        'endpoint_cases':compared,'menu_fixtures':rows,'actual_access':False})
    print(json.dumps(read(OUT/'CONTROLS_RESULT.json')))

def actual():
    control=read(OUT/'CONTROLS_RESULT.json')
    if control['status']!='PASS' or control['source_sha256']!=sha(Path(__file__)): raise ValueError('Controls/pin')
    brief=(ROOT/'scratch/luna_breadth_brief_v3.md').read_text(encoding='utf-8-sig')
    digest=re.findall(r'^SHA256:\s*([a-f0-9]{64})$',brief,re.M)
    if len(digest)!=1: raise ValueError('Exactly one brief digest required')
    save('ACTUAL_STARTED.json',{'utc':now(),'source_sha256':sha(Path(__file__)),
        'controls_sha256':sha(OUT/'CONTROLS_RESULT.json'),'expected_input_sha256':digest[0],
        'hypothesis':'Independent body emits2m coordinates; any length-preserving transposition finishes; minimum p=(-2m)%3 copies of one common filler are appended before visible triple packing. Odd triple counts imply exactly one final filler.',
        'menu':{'fillers':list(range(5)),'perms':[list(p) for p in PERMS],'observable_modes':[list(m) for m in MODES],
            'permutation_convention':'observed[j]=decoded[perm[j]]','settings':90,'body_names':NAMES,'body_lengths':LENGTHS},
        'scope':'First-eight repeatedly reused, markers absent. Include+forward uses only length increment and body tail; include+reverse is not testable without marker values. Omit+reverse is predicted weak from the published shared first output. No source, language, all-nine solution or independent statistical evidence follows from compatibility.',
        'decision':'All90 verdicts retained. No compatible setting closes only that precise framing mode; survivors supply only a necessary endpoint signature. No raw/ninth/private fixture access.'})
    save('ACTUAL_EXECUTION.json',{'utc':now()})
    raw=(ROOT/'scratch/luna_first_eight_input_v1.json').read_bytes()
    if hashlib.sha256(raw).hexdigest()!=digest[0]: raise ValueError('Input differs')
    data=json.loads(raw)
    rows=data['body_rows']
    if [r[0] for r in rows]!=NAMES or [len(r[1]) for r in rows]!=LENGTHS: raise ValueError('Body schema')
    bodies=[r[1] for r in rows]
    if any(type(c)is not int or not 0<=c<83 for b in bodies for c in b): raise ValueError('Label range')
    results=check(bodies,NAMES)
    if len(results)!=90: raise ValueError('Incomplete menu')
    summary=[{'marker':m,'direction':d,'settings':30,
        'compatible_settings':sum(r['compatible'] for r in results if (r['marker'],r['direction'])==(m,d))} for m,d in MODES]
    save('ACTUAL_RESULT.json',{'status':'COMPLETE_PENDING_INDEPENDENT_REVIEW','cases':results,'summary':summary,
        'input_sha256':digest[0],'all_first_body_labels_equal':len({b[0] for b in bodies})==1,
        'scope':'Necessary padding signature only; no columnar key, plaintext or solution. Unavailable reverse/include marker mode remains untested.'})
    print(json.dumps({'status':'COMPLETE','summary':summary}))

if __name__=='__main__':
    if sys.flags.optimize: raise RuntimeError('Assertions disabled')
    {'controls':controls,'actual':actual}[sys.argv[1]]()
