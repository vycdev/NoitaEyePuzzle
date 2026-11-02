"""Stage1: equality-only Eye read, sound exact state equations and controls."""
from form944_common import *
def main():
 clock('stage1_before');t=time.monotonic();assert read(R/'REPLAY.json')['label']=='PASS'
 source=ROOT/'results/c1k1_eye_run_20261102/generated/EYE_INPUT.json';assert sha(source)=='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
 assert not (R/'SKELETON_INPUT.json').exists(),'SINGLE_SKELETON_READ'
 q=read(source);cipher=q['ciphertext'];assert list(map(len,cipher))==L;write(G/'EYE_INPUT.json',q)
 rows=[]
 for i,j,f in TREE:
  mask=[a==b for a,b in zip(cipher[i][:64],cipher[j][:64])]; actual=next(t for t,x in enumerate(mask) if not x);assert actual==f
  kinds=['must_equal']*f+['must_differ']
  for t0 in range(f+1,min(f+4,64)):kinds.append('must_equal' if mask[t0] and mask[t0-1] else 'must_differ' if mask[t0]!=mask[t0-1] else 'free')
  kinds+=['free']*(64-len(kinds));rows.append(dict(i=i,j=j,first_fork=f,agreement_mask=''.join('1' if x else '0' for x in mask),plaintext_projection=kinds))
 assert rows[0]['agreement_mask'][:49]=='1'*24+'0'*4+'1'*4+'0'*4+'1'*13
 write(R/'SKELETON_INPUT.json',dict(source=str(source.relative_to(ROOT)),source_sha256=sha(source),use='ciphertext equality only; no key labels or decoding',pairs=rows,full_opening_tree=TREE,postfork_projection_scope='key-independent delay-window implications; subsequent free means no forced equality from the reset induction, with exact state equation retained'))
 exe=G/'skeleton';subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/form944_skeleton.cpp'),'-o',str(exe)],check=True,env=os.environ)
 out=subprocess.check_output([str(exe)],text=True);data=[json.loads(s) for s in out.splitlines()];assert len(data)==6 and all(r['random_key_pairs']==20000 for r in data);write(R/'SKELETON_CONTROLS.json',dict(passed=True,rows=data,source_sha256=sha(ROOT/'scripts/form944_skeleton.cpp')))
 descriptions={r: (ROOT/f'results/short_rule_crib_20261102/CRIB_MODE923_{r}.md').read_text().split('\n\n')[1] if r!='B2' else 'B2: hinged reflection x↔(a+w[a mod6]−x) mod n; visit x in circular order starting w[(a+1)mod6], retain first three disjoint pairs per region.' for r in RULES}
 for ri,rule in enumerate(RULES):
  (R/f'SKELETON_{rule}.md').write_text(f'''# Exact {rule} opening constraints — step944

This is an exact conditional equation system, with a sound key-independent ternary projection. It is not a claim that the postfork plaintext is identifiable from an equality mask alone.

{descriptions[rule]}

Use0-based framed positions. Let a_t be the letter, H_t=Σ(a_s+1) over max(0,t−3)≤s<t, r(i)=floor(83i/A). Every body resets to the same keyword-column/affine deck D_0. Emit c_t=D_t[r((a_t+H_t) mod A)]. Then D_(t+1)=D_t∘U_t with U_t(p)=p+1 mod83 for t<3, otherwise U_t(p)=T_(a_(t−3))(p)+1 mod83. T swaps exactly three disjoint pairs in each of the14-reader/13-nonreader regions. The pinned action rule above determines T; no action parameters are omitted.

For bodies i,j define rho_t=inverse(D_j,t)∘D_i,t, a permutation of positions. The exact necessary AND sufficient per-position constraint for equality is rho_t(r((a_i,t+H_i,t)mod A))=r((a_j,t+H_j,t)mod A); for inequality it is ≠. Propagate rho_(t+1)=inverse(U_j,t)∘rho_t∘U_i,t, rho_0=identity. This recurrence plus the fixed legal six-symbol key and all36 recorded masks is the complete constraint system. The affine face labels cancel from the pair equations; keyword column order and legal action aliases are retained in the search.

Induction: before the first ciphertext fork f, histories/decks match and the reader map is injective, hence letters match. At f they must differ. Decks still match at f through f+3 because the action using a_f occurs after emission f+3. Write δ_t=a_i,t−a_j,t mod A. In this window equality is equivalent to Σ_(s=f)^t δ_s=0. Therefore at f+1..f+3, two consecutive ciphertext equalities force equal current letters; an equality/inequality transition forces different current letters; two inequalities allow either (A≥3). These are the projected labels in SKELETON_INPUT.json. They are modular relational constraints, not independent fill-in-the-blank slots.

After f+3, three equal subsequent letters clear the naming memory but do not reset rho. Applying common U conjugates rho, so a nonidentity rho cannot become identity during a common-action suffix. Thus there is NO finite synchronization bound after a difference. An active differing action can leave states out of sync indefinitely; an action alias can leave them synchronized, and later differing actions can cancel. Equal ciphertext in the24/4/4/4/13 E1/W1 mask after the first return therefore does not force copied plaintext. The full opening tree supplies exact24/20/9/5/2-letter common prefixes and first-fork inequalities, and the recurrence supplies the remaining constraints. No RULE_SKELETON_IMPOSSIBLE conclusion is established.

Controls: {data[ri]['random_key_pairs']:,} random-key synthetic pairs, both alphabets; {data[ri]['position_checks']:,} position checks with zero violations. Complete binary letter domains at length5 under all256 binary-keyword×multiplier1..2×offset0..1 tuples retain full83-card/A27 geometry: {data[ri]['complete_binary_text_pairs']:,} ordered pairs, with exact truth-table enumeration of every equality mask and the state equation. This is a reduced plaintext/key-domain exhaustive check, not a fullA27/A30 key enumeration. Random postdelay witnesses: {data[ri]['equal_cipher_unequal_plain_after_delay']:,} equal-cipher/unequal-letter and {data[ri]['unequal_cipher_equal_plain_after_delay']:,} unequal-cipher/equal-letter cells. Single-edit common suffixes still out of sync at position63: {data[ri]['single_edit_still_unsynced_at63']:,}. Complete counts and masks are in SKELETON_CONTROLS.json.
''')
 charge('stage1_masks_proofs_random_and_brute',time.monotonic()-t);clock('stage1_complete',random_pairs=120000,brute_pairs=sum(r['complete_binary_text_pairs'] for r in data))
if __name__=='__main__':main()
