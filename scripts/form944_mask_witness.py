"""Language-free completion of ternary projections using legal known keys."""
from form944_common import *
import form944_physical as physical
def main():
 clock('stage1_supplement_mask_witness_before');t=time.monotonic();data=read(R/'SKELETON_INPUT.json')['pairs'];lines=[]
 for pos in range(64):
  parent=list(range(9))
  def root(x):
   while parent[x]!=x:x=parent[x]
   return x
  for row in data:
   if row['agreement_mask'][pos]=='1':parent[root(row['j'])]=root(row['i'])
  lines.append(' '.join(str(root(b)) for b in range(9)))
 for row in data:lines.append(' '.join(str({'free':0,'must_equal':1,'must_differ':2}[k]) for k in row['plaintext_projection']))
 p=G/'mask_constraints.txt';p.write_text('\n'.join(lines)+'\n');exe=G/'mask_witness';subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/form944_mask_witness.cpp'),'-o',str(exe)],check=True,env=os.environ)
 out=subprocess.check_output([str(exe),str(p),str(G)],text=True);rows=[json.loads(s) for s in out.splitlines()];assert len(rows)==12;checks=[]
 for r in rows:
  wp=G/f'witness_{r["rule"]}_{r["A"]}.jsonl';seen=[[set() for _ in range(64)] for _ in data];n=0
  for line in wp.read_text().splitlines():
   q=json.loads(line);pt=q['plaintext'];cipher=q['ciphertext'];assert physical.physical(pt,q['key'],q['rule'])==cipher;n+=1
   for ri,row in enumerate(data):
    i,j=row['i'],row['j'];assert ''.join('1' if a==b else '0' for a,b in zip(cipher[i],cipher[j]))==row['agreement_mask']
    for pos,(a,b) in enumerate(zip(pt[i],pt[j])):seen[ri][pos].add(a==b)
  unresolved=[]
  for ri,row in enumerate(data):
   for pos,kind in enumerate(row['plaintext_projection']):
    expect={True,False} if kind=='free' else {kind=='must_equal'}
    if seen[ri][pos]!=expect:unresolved.append(dict(i=row['i'],j=row['j'],position=pos,kind=kind,observed=sorted(seen[ri][pos])))
  assert len(unresolved)==r['unresolved_free_cells'];checks.append(dict(**r,independent_physical_witnesses=n,witness_sha256=sha(wp),complete_ternary_projection=not unresolved,unresolved=unresolved))
 write(R/'MASK_WITNESSES.json',dict(rows=checks,all_masks_realized=all(r['successful_known_keys']>=20 for r in rows),all_ternary_cells_exact=all(not r['unresolved'] for r in checks),scope='All36 same-clock first64 agreement masks ONLY; no actual Eye label values, cross-clock symbol equality, natural-language claim or fitted key. All keys random and supplied; plaintext construction matches the exposed equality class.'))
 for rule in RULES:
  rs=[r for r in checks if r['rule']==rule];doc=R/f'SKELETON_{rule}.md';tag='## Full-mask constructive completion'
  if tag not in doc.read_text():
   with doc.open('a') as f:f.write('\n'+tag+'\n\n'+f'The post-seal, answer-free supplement realizes all36 first64 equality masks under {sum(r["successful_known_keys"] for r in rs)} supplied random legal keys across both alphabets. For A27/A30 respectively, unresolved FREE cells are {[r["unresolved_free_cells"] for r in rs]}. Every saved witness is independently physically re-encrypted. If these counts are zero, every FREE cell has both an equal-letter and a different-letter full-mask witness; hence neither equality nor inequality is implied there. Together with the MUST proofs above this certifies the exact ternary table for the stated same-clock mask information, while the state recurrence retains all joint relational constraints. This supersedes the earlier conservative-projection caveat in the case of complete witness coverage. It proves RULE_SKELETON_POSSIBLE for this mask, not a fit to actual Eye faces or cross-clock repetitions. See MASK_WITNESSES.json and SKELETON_WITNESSES.md.\n')
 (R/'SKELETON_WITNESSES.md').write_text('''# Full-mask constructive certificates —944

This supplement uses only the previously published equality masks. At each time, intersect the available reader faces within each equality class and use exact bipartite matching to assign distinct faces to distinct classes. Under a supplied random legal key, each chosen face uniquely determines the current plaintext letter after subtracting naming history. Advance the actual physical decks and repeat. Every saved packet is independently re-encrypted with the separate encoder.

If both equal and unequal plaintext letters are exhibited for a cell labeled FREE, that cell cannot be forced equal or forced different by these masks within the full legal model. Combined with the induction/modular proofs for MUST cells, a complete set of such witnesses makes the ternary projection exact. MASK_WITNESSES.json reports any cells still lacking both witnesses; no missing witness is called a proof. The underlying exact state recurrence remains complete regardless. This construction tests mask compatibility, with known keys and random-letter texts; it supplies no cipher-key fit, natural text or owner recovery credit. Actual Eye labels and cross-position repetitions are not inputs to this construction.
'''+ '\n\n'.join(f'{r["rule"]} A{r["A"]}: {r["successful_known_keys"]} successful legal keys; {r["free_cells"]} free cells; {r["unresolved_free_cells"]} unresolved; {r["independent_physical_witnesses"]} independent saved physical checks.' for r in checks)+'\n')
 charge('stage1_supplement_full_mask_constructive_certificates',time.monotonic()-t);clock('stage1_supplement_mask_witness_complete',complete=all(not r['unresolved'] for r in checks),rows=rows)
if __name__=='__main__':main()
