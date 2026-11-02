from replay_native917 import *
checkpoint('stage0_replay_before');t=time.monotonic()
q=read(D904/'pilot_sealed_answers/pilot_0_PLANT.json');p=natural(27,SETS[27]['P'][0],904400000);k=ENC.key(random.Random(904400001),27)
assert p=={x:q[x] for x in p} and k==q['key'];cipher=ENC.encode(p['plaintext'],**k);assert cipher==q['ciphertext']
i=read(D904/'pilot_inputs/pilot_0_PLANT.json');expected=read(D904/'pilot_outputs/pilot_0_PLANT.json');n=Native();ls,lr=n.labels(cipher,27);s=n.search(cipher,27,i['fixed'],cap=60,labelset=ls)
keys=['found','best_key','plaintext','score','tested_words','legal_above_both','failed_words','capped','word_prunes','completed_token_checks']
assert all(s[x]==expected[x] for x in keys)
c=load('physical917',S/'checker898.py');assert c.physical(p['plaintext'],k)==cipher and c.physical(cipher,k,True)==p['plaintext']
write(R/'CONTROL.json',dict(label='PASS',case=i['case'],plaintext_hash=digest(p['plaintext']),ciphertext_hash=digest(cipher),exact_native_fields=keys,found=s['found'],tested_words=s['tested_words'],independent_reencrypt=True,seconds=time.monotonic()-t))
charge('stage0_exact_replay',time.monotonic()-t);checkpoint('stage0_complete',control='PASS')
