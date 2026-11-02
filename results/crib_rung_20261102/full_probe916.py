from common916 import *
clock('stage2_full_size_KP_FULL_CR_ALL_before')
# This exposed stage2 packet is separate from fresh pilot/gate plants.
p=read(G/'inputs/kp_all_0.json');t=read(G/'answers/kp_all_0.json');inp=dict(p,crib=t['source']['pt']);ip=G/'solver_inputs/full_all_probe.json';op=G/'outputs/full_all_probe.json';write(ip,inp);write(D/'FULL_ALL_FREEZE.json',dict(input=pin(ip),solver=pin(D/'full916.py'),cap=600,regime='KP_FULL',level='CR_ALL',no_hidden_key_components=True,exposed_positive_control=True))
tic=time.monotonic();log=G/'full_all_probe.log'
with log.open('w') as f:
 child=subprocess.Popen([str(Path('/Users/vycdev/eyeloop/venv/bin/python')),'-B',str(D/'full916.py'),str(ip),str(op),'--cap','600'],stdout=f,stderr=subprocess.STDOUT)
 try:child.wait(timeout=630)
 except subprocess.TimeoutExpired:
  child.kill();child.wait();write(op,dict(status='UNKNOWN',seconds=time.monotonic()-tic,reason_unknown='own-child hard630s watchdog; no witness',plaintext=[],key=None))
 if child.returncode and not op.exists():raise RuntimeError(('KP_FULL child failed',child.returncode))
charge('KP_FULL_CR_ALL_probe',time.monotonic()-tic);write(D/'FULL_ALL_SEAL.json',dict(output=pin(op),utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_answer_grade=True));z=read(op)
r={k:v for k,v in z.items() if k not in ['key','plaintext']};r.update(id='full_all_probe',regime='KP_FULL',level='CR_ALL',exact_plaintext=z['plaintext']==t['source']['pt'],exact_reencryption=z['status']=='SAT' and all(PH.encrypt(z['key'],b)==c for b,c in zip(z['plaintext'],p['cipher'])),matched_geometry=sum(t['ciphertext_isomorphs'])==18)
write(D/'FULL_ALL_PROBE.json',r);clock('stage2_full_size_KP_FULL_CR_ALL_complete',**{k:r[k] for k in ['status','seconds','exact_plaintext','exact_reencryption']})
