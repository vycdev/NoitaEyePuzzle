import itertools,json,math,hashlib
from model import *
clock('before_stage2_control_construction')
protocol={
 'task':'step142 ciphertext-only TC differential crib rung','start_utc':'2026-10-29T14:21:59Z','cap_awake_seconds':12600,'namespace':NS,
 'resources':{'workers':1,'threads':1,'subagents':0},'synthetic_only':True,
 'rungs':[11,17,29], 'alphabet':'anonymous proportional round(27*N/83), at least3; global renaming quotiented by sorted readers',
 'TC':'N sites; F=floor(N/2) contains all A readers; fixed emit-then-pull actions U=S*T, T product of m=round(16*N/83) transpositions; c=.015673386; universal no-double. D=identity coordinate gauge.',
 'structural_source':'Support abstraction of exact arm-A+BE(3): declared opening tree; latent common base and unconstrained post-opening Bernoulli substitutions (no hard count bound); one unknown common motif of scaled length24..30 with two required copies in bodies1/2 at scaled offsets30/35 and unknown legal starts; optional copies may be absent; hierarchical BE block at fork+1 on one unknown child. No natural-language or finite-book restriction and no supplied true equality mask.',
 'scope':'Exact structural feasibility envelope, not exact natural-source posterior or full TC generator distribution. Reduced packets sample uniform anonymous base/motif/block tokens and .12 background substitutions, retaining required copies; no public text used in reduced pilot.',
 'scaling':'Strict fork nesting preserved by sequential max(previous+1,round(original*N/83)); proportional lengths, m, alphabet, motif lengths/offsets and block lengths.',
 'controls':{'same_source_wrong_key':'Same texts encrypted under a different single common TC key. This is a valid alternative positive control, NOT a null under existential unknown-key recovery.',
 'shuffled_pair_alignment':'Independently rotate each post-opening suffix, retain complete labels and recompute all36 returns; distortion control, not guaranteed outside support.',
 'no_edit':'Same arm-A structural source with no added BE block; baseline forks/substitutions/required copies remain. Degenerate positive, not guaranteed outside BE support.',
 'matched_null':'Each body uses its own independent TC key, same source. No common planted key; an accidental legal common-key witness still counts as null witness.',
 'fully_known':'N7,A2,m1; all126 binary reset words lengths1..6, fully supplied plaintext; recover actions/readers by output-path propagation, then same CP encoding checks full witness. Only accepted if all7 sites covered and exact actions recovered; no known key supplied to propagator.'},
 'pilot':{'cases':4,'ids':[142100000+i for i in range(4)],'nulls_per_case':2,'nulls':['independent_body_keys','shuffled_alignment'],
 'solver':'single-thread CP-SAT; unknown sorted readers, common S, m swap endpoints per letter, all deck states and all plaintext; source structure and every ciphertext label enforced; classes analytically eliminated with constructive positive-support certificate.',
 'seconds_first_solution':120,'seconds_second_structure':60,'seconds_null':120,'random_seed':142000000,
 'success':'A legal complete physical re-encryption AND canonical reader/action tuple exactly equal planted (global ciphertext-coordinate and alphabet gauge removed). A distinct observational action tuple is ambiguity, not recovered planted structure. At least3/4 and zero complete legal null witnesses; stop first failing rung.',
 'equivalence':'Enumerate/project distinct physical (reader,action) tuples by blocking them, not S decompositions or ordered swap factorizations; second witness gives >=2, timeout unknown. For each physical tuple, exactly C(N-A,F-A) positive-support class partitions; enumerate all at N11. Larger sets are lower bounds, not exhaustive counts.',
 'blinding':'Answers not loaded by solver process; inputs and generated/answers separate. Same workspace owner can access both: dataflow answer withholding, not permissions isolation. Every output hashed before evaluator loads answers.'},
 'reading':'CRIB RUNG PASS only if rung criterion met. PARTIAL if multiple certified physical/class keys prevent identification; FAIL if no recovered structure or invalid equality premise. Timeouts UNKNOWN for model exclusion. No owner recovery-gate credit.'}
save('PROTOCOL.json',protocol)
save('PROTOCOL_SEAL.json',{'sha256':hashlib.sha256(ROOT.joinpath('PROTOCOL.json').read_bytes()).hexdigest(),'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})
# Construct and seal THREE named controls before any solving.
p=params(11);base,ans=plant(p,142010000)
wrong=canonical(make_key(p,rng('control_wrong_key')));wrongpacket={**base,'id':'control_same_source_wrong_key','ciphertext':encode(wrong,ans['plaintext'])};wrongpacket['returns']=observations(wrongpacket['ciphertext'])
assert wrongpacket['ciphertext']!=base['ciphertext']
shuffled=json.loads(json.dumps(base));shuffled['id']='control_shuffled_pair_alignment';rr=rng('control_alignment')
opens=[5,5,5,2,3,2,4,4,4]
for i,row in enumerate(shuffled['ciphertext']):
 at=opens[i]+1;tail=row[at:];d=rr.randrange(1,len(tail));row[at:]=tail[d:]+tail[:d]
shuffled['returns']=observations(shuffled['ciphertext'])
copy,copyans=plant(p,142010001,False);copy['id']='control_no_edit'
for name,packet in [('same_source_wrong_key',wrongpacket),('shuffled_pair_alignment',shuffled),('no_edit',copy)]:save('generated/control_'+name+'.json',packet)
save('generated/control_answers.json',{'base':ans,'wrong_key':wrong,'no_edit':copyans})
controlpins=[{'name':name,'input_sha256':hashlib.sha256(ROOT.joinpath('generated/control_'+name+'.json').read_bytes()).hexdigest()} for name in ['same_source_wrong_key','shuffled_pair_alignment','no_edit']]
save('CONTROL_PACKET_SEALS.json',{'constructed_before_any_solving':True,'packets':controlpins,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})
# Add known-text case only AFTER three controls were sealed.
kp={'n':7,'a':2,'f':3,'m':1};r=rng('known_control')
for known_attempt in range(100000):
 key=make_key(kp,r);seen=set(key['read'])
 for _ in range(4):seen|={U[x] for U in key['actions'] for x in seen}
 if len(seen)==7:break
else:raise RuntimeError('known fixture reachability')
words=[list(w) for L in range(1,7) for w in itertools.product(range(2),repeat=L)]
key,words=canonical(key,words)
ct=encode(key,words)
save('generated/fully_known_input.json',{'params':kp,'plaintext':words,'ciphertext':ct})
save('generated/fully_known_answer.json',key)
save('CONTROL_CONSTRUCTION.json',{'verdict':'BUILT_AND_HASHED','three_packets':controlpins,'known_input_sha256':sha({'plaintext':words,'ciphertext':ct}),'notes':['Same-source common wrong key is in-model; it cannot coherently be required to have zero existential witnesses.','No-edit control is a source degeneracy control; baseline structure is preserved.']})
clock('stage2_control_construction_checkpoint')
print(json.dumps({'controls':controlpins,'fully_known_reset_messages':len(words),'fully_known_characters':sum(map(len,words)),'known_fixture_attempts':known_attempt+1}))
