from common916 import *
clock('stage2_repaired_full_size_KP_FULL_CR_ALL_before')
p=read(G/'inputs/kp_context_1.json');truth=read(G/'answers/kp_context_1.json');ip=G/'solver_inputs/full_context_probe.json';op=G/'outputs/full_context_probe.json';write(ip,dict(p,crib=truth['source']['pt']));write(D/'FULL_CONTEXT_FREEZE.json',dict(input=pin(ip),solver=pin(D/'full916.py'),source=pin(D/'source916.py'),cap=600,regime='KP_FULL',level='CR_ALL',ciphertext_isomorphs=sum(truth['ciphertext_isomorphs']),frozen_before_solve=True,no_hidden_key_components=True))
tic=time.monotonic()
with (G/'full_context_probe.log').open('w') as f:
 child=subprocess.Popen(['/Users/vycdev/eyeloop/venv/bin/python','-B',str(D/'full916.py'),str(ip),str(op),'--cap','600'],stdout=f,stderr=subprocess.STDOUT)
 try:child.wait(timeout=630)
 except subprocess.TimeoutExpired:child.kill();child.wait();write(op,dict(status='UNKNOWN',seconds=time.monotonic()-tic,reason_unknown='own-child hard630s watchdog',plaintext=[],key=None))
 if child.returncode and not op.exists():raise RuntimeError(('KP_FULL child failed',child.returncode))
charge('KP_FULL_CR_ALL_repaired_probe',time.monotonic()-tic);write(D/'FULL_CONTEXT_SEAL.json',dict(output=pin(op),utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_answer_grade=True));z=read(op);r={k:v for k,v in z.items() if k not in ['key','plaintext']};r.update(id='full_context_probe',language='fi',regime='KP_FULL',level='CR_ALL',exact_plaintext=z['plaintext']==truth['source']['pt'],exact_reencryption=z['status']=='SAT' and all(PH.encrypt(z['key'],b)==c for b,c in zip(z['plaintext'],p['cipher'])),matched_geometry=sum(truth['ciphertext_isomorphs'])==18)
write(D/'FULL_CONTEXT_PROBE.json',r);clock('stage2_repaired_full_size_KP_FULL_CR_ALL_complete',**{k:r[k] for k in ['status','seconds','exact_plaintext','exact_reencryption']})
