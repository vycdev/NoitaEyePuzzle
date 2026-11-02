"""Read-only historical pins, exact repaired R0 replay, initial framing controls."""
from arc_frontend_common import *
from arc_frontend_check import check
import subprocess, shutil

def setup():
    clock('stage0_before', owned=['scripts/arc_frontend*','results/arc_frontend_20261102/','notes/ARC_FRONTEND_20261102.md','notes/pending/step924_IDEAS_ROWS.md'])
    paths=[
      'AGENTS.md','notes/CRIB_RUNG_20261102.md','notes/JOINT_PAIRS_20261102.md',
      'notes/LABEL_WALL_20261102.md','notes/LABEL_LEARNING_20261102.md',
      'results/crib_rung_20261102/solve916.py','results/crib_rung_20261102/solver916.cpp',
      'results/crib_rung_20261102/full916.py','results/crib_rung_20261102/source916.py',
      'results/crib_rung_20261102/context_source916.py','results/crib_rung_20261102/FORM.md',
      'results/crib_rung_20261102/FORM.json','results/crib_rung_20261102/SOURCE_AMENDMENT.md',
      'results/crib_rung_20261102/r0_916.py','results/crib_rung_20261102/r0_context916.py',
      'results/crib_rung_20261102/R0_CONTEXT.json','results/crib_rung_20261102/R0_CONTEXT_SEAL.json',
      'results/crib_rung_20261102/independent916.py','results/crib_rung_20261102/pins/sampler867.py',
      'results/crib_rung_20261102/pins/solver867.cpp','results/crib_rung_20261102/pins/encoder788.py',
      'results/crib_rung_20261102/pins/PASSAGE_POSITIONS.json',
      'results/joint_pairs_20261102/joint920.cpp','results/joint_pairs_20261102/study920.py',
      'results/joint_pairs_20261102/CIPHERTEXT_FRAMING_AUDIT.json',
      'results/joint_pairs_20261102/context920.py','results/map_key_constraints_20261102/POSITIONS.json',
      'results/b2_eye_crib_20261102/MENU_COMPACT.json','results/b2_eye_crib_20261102/MENU_DELIVERY.json',
      'results/b2_eye_crib_20261102/MENU.md','results/b2_eye_crib_20261102/SOURCES.json',
      'scripts/b2_eye_crib_common.py','results/small_key_longjob_20261102/READABILITY_V3.md',
      'results/small_key_longjob2_20261102/BOOKS_A27.json',
      'results/small_key_longjob2_20261102/BOOKS_A30_V31.json']
    pins=[pin(ROOT/p) for p in paths]
    rd=next(x for x in pins if x['path'].endswith('/READABILITY_V3.md'))
    assert rd['sha256']=='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69'
    menu=read(ROOT/'results/b2_eye_crib_20261102/MENU_COMPACT.json')
    assert menu['full_menu_sha256'].startswith('25e44ef3')
    write(D/'PINS.json',dict(files=pins,menu_full_unavailable_in_clone=not (ROOT/'results/b2_eye_crib_20261102/MENU.json').exists(),
      full_menu_hash=menu['full_menu_sha256'],compact_delivery_equivalence='MENU_DELIVERY.json commits every ordered guess/provenance field; shapes pinned in scripts/b2_eye_crib_common.py known()',
      forbidden_inputs_opened=0))
    tic=time.monotonic()
    subprocess.run(['clang++','-std=c++17','-O2',str(ROOT/'results/crib_rung_20261102/pins/solver867.cpp'),'-o',str(G/'solver867')],check=True)
    charge('stage0_compile_R0',time.monotonic()-tic)
    prior=Path('/Users/vycdev/code/NoitaEyePuzzle/results/crib_rung_20261102/generated')
    p=read(prior/'inputs/r0ctx_0.json'); t=read(prior/'answers/r0ctx_0.json')
    original_pins=[pin(prior/'inputs/r0ctx_0.json'),pin(prior/'answers/r0ctx_0.json')]
    lines=[f"83 27 9 5 {p['solver_seed']}", ' '.join(map(str,t['key']['read'])),
           ' '.join(map(str,t['key']['D'])), ' '.join(map(str,maps(t['key'])))]
    lines += [str(len(c))+' '+' '.join(map(str,c)) for c in p['cipher']]
    ip=G/'r0.txt';op=G/'r0.json';ip.write_text('\n'.join(lines)+'\n')
    tic=time.monotonic();subprocess.run([str(G/'solver867'),str(ip),str(op)],check=True,timeout=10);charge('stage0_R0',time.monotonic()-tic)
    z=read(op)
    assert z['status']=='SAT' and z['plaintext']==t['source']['pt'] and z['T']==maps(t['key'])
    assert all(PH.encode(t['key'],b)==c for b,c in zip(z['plaintext'],p['cipher']))
    replays=[]
    for i in range(2):
        pp=read(prior/f'inputs/r0ctx_{i}.json'); a=check(pp['cipher']);assert a['passed'] and a['relations_passed']==18
        replays.append(dict(id=pp['id'],input=pin(prior/f'inputs/r0ctx_{i}.json'),**a))
    write(D/'STAGE0.json',dict(passed=True,R0=dict(id=p['id'],input_pins=original_pins,characters=1027,status='SAT',exact_actions=True,exact_plaintext=True,reencryption=True,nodes=z['nodes'],output=pin(op)),framing=replays))
    clock('stage0_complete',R0_exact=True,framing=[x['relations_passed'] for x in replays])
if __name__=='__main__':setup()
