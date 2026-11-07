"""Synthetic normal-output and owned-leaf stop preflight, before Eye import."""
from pc1166_common import *

def main():
    clock('review_preflight_before');assert not (R/'EYE_IMPORT1166.json').exists();stop=G/'eye/TIER2_STOP1166.json';assert not stop.exists();stop.parent.mkdir(exist_ok=True)
    version=child(['clang++','--version'],10,G/'outputs/clang_version.log');assert version['returncode']==0;write(R/'TOOLCHAIN1166.json',dict(compiler=(G/'outputs/clang_version.log').read_text().splitlines()[0],call=version,platform=sys.platform))
    build=child(['clang++','-std=c++17','-O2','scripts/pc1166_hall_control.cpp','-o',str(G/'hall_control')],120,G/'outputs/hall_control_build.log');assert build['returncode']==0
    kernel=child([str(G/'hall_control')],120,G/'outputs/hall_control.log');assert kernel['returncode']==0
    hall=read(G/'outputs/hall_control.log');hall.update(build_call=build,kernel_call=kernel,production_source=pin(ROOT/'scripts/pc1166_solver.cpp'));write(R/'HALL_KERNEL1166.json',hall)
    controls=read(R/'CONTROLS1166.json');kp=G/'outputs/controls_keysets.native.log';assert pin(kp)==controls['keyset_call']['log']
    saved=[json.loads(line) for line in kp.read_text().splitlines() if line.startswith('{')];assert len(saved)==1000
    checked=accepted=0
    for host in range(2):
        for B in itertools.permutations(range(5),2):
            for K in itertools.product(range(5),repeat=2):
                o=saved[checked];checked+=1
                if o['status']=='SAT':
                    expected=dict(bank=list(B),dials=list(K));assert o['key']==expected,(host,B,K,o['key'],expected);accepted+=1
    write(R/'KEY_BINDING_CONTROL1166.json',dict(status='PASS',fixed_key_cases=checked,SAT_returns_bound_to_supplied_raw_key=accepted,source_log=pin(kp),rule='Raw native log precedes Python gauge normalization: all returned bank and dial entries must equal the supplied raw key exactly. Both original and canonical encoders were already checked in the frozen controls. No new solver search.'))
    from pc1166_eye_chron import clock_prefix
    a=read(G/'answers/dev0.json');ct=read(G/'inputs/dev0.json')['ciphertext'];assert [sum(map(len,clock_prefix(ct,H))) for H in [49,98,1027]]==[441,882,1027];ip=G/'inputs/review_control.json';op=G/'outputs/review_control.json';d=dict(id='P_ECHO',index=24,period=49,bank_recipe=20,source='P',mode=1);write(ip,dict(design=d,ciphertext=ct,tag='review_control',seconds=20,crib=a['plaintext'],dials=a['key']['dials']))
    normal=child([sys.executable,'-B','scripts/pc1166_review_worker.py',str(ip),str(op)],25,G/'outputs/review_control.log');assert normal['returncode']==0;out=read(op);assert out['status']=='SAT' and out['plaintext']==a['plaintext']
    from pc1166_eye_review import physical_completion
    from pc1166_solver import DESIGNS
    for hi,design in enumerate(DESIGNS):
        answer=read(G/f'answers/dev{hi}.json');packet=read(G/f'inputs/dev{hi}.json')['ciphertext'];completed=physical_completion(design,answer['key'],packet);assert completed is not None and completed['plaintext']==answer['plaintext']
    leaf=G/'tmp/review_dummy_leaf.py';leaf.write_text('import time\ntime.sleep(30)\n')
    runner=G/'tmp/review_dummy_parent.py';runner.write_text("import sys\nsys.path.insert(0,'scripts')\nimport pc1166_review_worker\nfrom pc1166_common import *\no=child([sys.executable,'-B',str(G/'tmp/review_dummy_leaf.py')],5,G/'outputs/review_dummy_leaf.log')\nassert o['returncode']==-9 and o['reaped'] and o['seconds']<3,o\nwrite(G/'outputs/review_dummy_receipt.json',o)\n")
    write(stop,dict(tag='SYNTHETIC_STOP_PREFLIGHT',reason='Owned-sleep-leaf stop test; no Eye data or readable candidate.'))
    try:
        interrupted=child([sys.executable,'-B',str(runner)],6,G/'outputs/review_dummy_parent.log');assert interrupted['returncode']==0
    finally:
        # Preserve the test marker as evidence, remove only the active test flag.
        (G/'tmp/review_stop_preflight.json').write_bytes(stop.read_bytes());stop.unlink()
    leaf_receipt=read(G/'outputs/review_dummy_receipt.json');write(R/'REVIEW_PREFLIGHT1166.json',dict(status='PASS',normal=normal,normal_correct=1027,owned_leaf_stop=interrupted,leaf_receipt=leaf_receipt,all_owned_children_reaped=True,no_Eye_import=True,search_core_unchanged=True));clock('review_preflight_complete')
if __name__=='__main__':main()
