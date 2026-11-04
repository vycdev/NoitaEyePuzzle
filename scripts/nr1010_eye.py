"""Task-local frozen samples and certified Eye-parent-null puzzle replays."""
import argparse
import ctypes as CT
import importlib.util
from collections import Counter
from nr1010_common import *
from nr1010_solver import Solver,alphabet

def freeze():
    clock('STAGE2_EYE_SAMPLE_FREEZE_BEGIN');samples=[]
    for step,arm,n,A in [(1004,'KAL_FI_R2_A30',500,30),(1004,'KANTELETAR_R2_A30',500,30),(1002,'A27',500,27)]:
        menu=read(hist(step,f'menu_{arm}.json'))
        selected=list(enumerate(menu['real']))
        selected.sort(key=lambda ir:hashlib.sha256(f'1010000001:{step}:{arm}:{ir[0]}:{digest(ir[1]["prefixes"])}'.encode()).hexdigest())
        for i,r in selected[:n]:
            samples.append({'step':step,'arm':arm,'index':i,'rank':i+3 if step==1004 else i+1,
               'A':A,'id':r['id'],'prefixes':r['prefixes'],'crib_sha256':digest(r['prefixes'])})
    write(GEN/'eye_samples.json',samples)
    write(OUT/'EYE_SAMPLE_FREEZE1010.json',{'seed':1010000001,'order':'SHA256(seed:step:arm:index:canonical_prefix_hash)',
      'sample_file_sha256':sha(GEN/'eye_samples.json'),'entries':len(samples),'arms':dict(Counter(s['arm'] for s in samples)),
      'before_eye_read':True,'before_eye_hash':True,'source_menus':{f'{s}:{a}':sha(hist(s,f'menu_{a}.json')) for s,a in {(r['step'],r['arm']) for r in samples}},
      'null_seeds':{'A27':[1010900000+i for i in range(4)],'A30':[1010900004+i for i in range(4)]},
      'null_scope':'every sampled entry at its alphabet on each of four certified Eye-parent nulls before any parent search',
      'call_cap_seconds':60,'keywords':'full A^2','max_witnesses':1000})
    clock('STAGE2_EYE_SAMPLE_FROZEN',entries=len(samples),eye_read=False)

def load_null_module():
    # Only the pinned959 builder/certificate functions, without its runner or
    # shared output paths. The copied module has task-local globals.
    source=(ROOT/'scripts/efrt959_nulls.py').read_text()
    source=source.replace('from efrt959_common import *','from nr1010_common import *\nG=GEN\nR=OUT')
    source=source.replace('from efrt959_frame import NAMES,LENGTHS,lcp',
      "NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']\nLENGTHS=[98,102,117,101,136,123,118,119,113]\nfrom nr1010_tree import lcp")
    p=GEN/'nr1010_null_builder.py';p.write_text(source)
    spec=importlib.util.spec_from_file_location('nr1010_null_builder',p);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module

def nulls():
    clock('STAGE2_EYE_ACCESS_AND_NULL_BUILD_BEGIN')
    freeze=read(OUT/'EYE_SAMPLE_FREEZE1010.json');assert sha(GEN/'eye_samples.json')==freeze['sample_file_sha256']
    # The packet is first opened only after the sample seal and synthetic controls.
    p=hist(1004,'EYE_INPUT.json')
    expected=read(ROOT/'results'/HIST['1004']/'EYE_ACCESS1004.json')
    write(OUT/'EYE_ACCESS1010.json',{'utc':dt.datetime.now(dt.timezone.utc).isoformat(),'path':str(p),
       'sha256':sha(p),'sample_seal_sha256':sha(OUT/'EYE_SAMPLE_FREEZE1010.json'),'prior_allnine_calibration':True,
       'prediction':'none: independent finite-menu replay of already completed Eye calls'})
    packet=read(p);C=packet.get('ciphertext',packet.get('C'));assert C is not None
    write(GEN/'EYE_INPUT.json',{'ciphertext':C})
    module=load_null_module()
    lib=GEN/'null_938_943.dylib'
    subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/lfn981_null_kernel.cpp'),str(ROOT/'scripts/lfn981_null_detect.cpp'),'-o',str(lib)],check=True,env=os.environ.copy())
    hits=module.independent_blocks(C);certs=[]
    assert module.native_blocks(C,'938_943')==hits
    for A,seeds in [(27,freeze['null_seeds']['A27']),(30,freeze['null_seeds']['A30'])]:
        for i,seed in enumerate(seeds):
            null,cert=module.generate(C,seed,hits=hits)
            assert cert['label']=='NULL_CERTIFIED'
            write(GEN/f'null_A{A}_{i}.json',{'ciphertext':null})
            certs.append({'A':A,'i':i,**cert})
    write(OUT/'EYE_NULL_CERTS1010.json',{'rows':certs,'builder_sha256':sha(ROOT/'scripts/efrt959_nulls.py'),
         'copied_adapter_sha256':sha(GEN/'nr1010_null_builder.py'),'library_sha256':sha(lib),'detector_agrees':True})
    clock('STAGE2_EYE_PARENT_NULLS_CERTIFIED',nulls=8,blocks=len(hits))

def replay():
    clock('STAGE2_EYE_REPLAY_BEGIN');samples=read(GEN/'eye_samples.json');records=[]
    parent=read(GEN/'EYE_INPUT.json')['ciphertext'];stopped=False
    def run(solver,C,s,kind,i):
        p=[[alphabet(s['A']).index(c) for c in row] for row in s['prefixes']]
        r=solver.solve(C,p,s['A'],cap=60)
        output=GEN/'eye_outputs'/f"{kind}_A{s['A']}_{i}_{s['arm']}_{s['index']:05d}.json"
        write(output,r)
        row={'kind':kind,'null':i,'arm':s['arm'],'A':s['A'],'index':s['index'],'rank':s['rank'],
            'status':r['status'],'keys':len(r['witnesses']),'seconds':r['seconds'],'output_sha256':sha(output),'output_path':str(output),
            'input_ciphertext_hash':digest(C),'crib_hash':s['crib_sha256']}
        records.append(row)
        if r['witnesses']:
            write(OUT/'EYE_WITNESS_STOP1010.json',{'row':row,'witnesses':r['witnesses'],'allnine_independent_reencryption':True,
              'texts':['\n'.join(''.join(alphabet(s['A'])[a] for a in p) for p in w['text']) for w in r['witnesses']]})
            return False
        return r['status']=='EMPTY'
    with Solver() as solver:
        for A in [27,30]:
            subset=[s for s in samples if s['A']==A]
            for i in range(4):
                C=read(GEN/f'null_A{A}_{i}.json')['ciphertext']
                for s in subset:
                    if not run(solver,C,s,'NULL',i):stopped=True;break
                write(GEN/'eye_progress.json',records)
                print('NULL',A,i,len(records),'stopped',stopped,flush=True)
                if stopped:break
            if stopped:break
        if not stopped:
            write(OUT/'EYE_NULL_EMPTY_SEAL1010.json',{'before_parent_calls':True,'calls':len(records),'records_sha256':digest(records),
                'empty':all(r['status']=='EMPTY' for r in records)})
            for s in samples:
                if not run(solver,parent,s,'EYE',0):stopped=True;break
                if len(records)%250==0:print('EYE',len(records),flush=True)
    write(GEN/'eye_calls.json',records)
    summary={'calls':len(records),'by_kind':dict(Counter(r['kind'] for r in records)),'keys':sum(r['keys'] for r in records),
      'caps':sum('CAP' in r['status'] for r in records),'stopped':stopped,'all_outputs_sealed':True,
      'records_file_sha256':sha(GEN/'eye_calls.json'),'arms':{arm:dict(Counter(r['kind'] for r in records if r['arm']==arm)) for arm in {s['arm'] for s in samples}}}
    write(OUT/'EYE_REPLAY1010.json',summary)
    clock('STAGE2_EYE_REPLAY_SEALED',**summary)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=['freeze','nulls','replay']);args=ap.parse_args();globals()[args.stage]()
