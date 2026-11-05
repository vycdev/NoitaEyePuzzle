"""Pre-census proofs, transported-menu deduplication and root accounting."""
from lf1046_io import *
clock('stage1_proofs_before')
rows=[]
for a in [27,30]:
 for h in [1,2]:
  entries,meta=menus(a,h);write(G/f'menu_A{a}_h{h}.json',entries);meta['transported']=pin(G/f'menu_A{a}_h{h}.json');rows.append(meta)
# Exact physical formula and constructive gauge, independently check every
# keyword and every first letter on both production alphabets.
formula=[];paircounts=[]
for a in [27,30]:
 n=83;checked=0;maxclasses=0;h1=h2=raw1=raw2=0
 for x,k in itertools.product(range(a),repeat=2):
  rs,H,moves=geometry('M61_A4',n,a,x,k)
  values=[moves[z][rs[z]]for z in range(a)]
  expected=[82 if(z+k)%a==0 else(2*((-x)%a)-1)%n for z in range(a)]
  assert values==expected
  classes=collections.defaultdict(list)
  for z,v in enumerate(values):classes[v].append(z)
  assert len(classes)==(1 if x==0 else 2)
  h1+=len(classes);h2+=len(classes)*a;raw1+=a;raw2+=a*a;checked+=a;maxclasses=max(maxclasses,len(classes))
  # Every second letter has a distinct emitted card from the first, under
  # every first class. The pair constraint need not have a unique key.
  for z in [v[0]for v in classes.values()]:
   for s in range(a):assert moves[s][values[z]]!=moves[s][rs[s]]
 formula.append(dict(A=a,keyword_roots=a*a,physical_first_letter_checks=checked,maximum_first_letter_classes=maxclasses,ENCIPH_1_reduced_roots=h1,ENCIPH_2_reduced_roots=h2,ENCIPH_1_raw_roots=raw1,ENCIPH_2_raw_roots=raw2,DETACH_roots=a*a))
proofs=dict(
 DETACH='For h=1,2 remove positions0..h-1 of every framed body. At retained framed positionh begin from one common reset, with the old crib suffix crib[h:] and all later coordinates mapped t_retained+h. Lengths and every fork decrease byh. No leading symbol is enciphered or supplied as a letter.',
 INDICATOR='Let H_k be the fixed chart, q a free bijection, and R any ONE common permutation of83physical card positions selected by the common leader. Set q0=H_k^-1 R H_k q. Initial positions agree pointwise, so all later outputs, forced bindings and actions agree. Conversely apply R^-1. Thus arbitrary common initial deck permutations, including any shared finite legal preaction sequence, reduce exactly to DETACH_h with729(A27)/900(A30)roots. This does not cover different R_b per body, nonbijective/multiple-card states, changed readers, changed keyword/action table or phase, additional hidden memory, or an indicator restricting q rather than allowing arbitrary q. A restricted-q indicator is at most a subset, not proven equal.',
 ENCIPH='Unknown leading letters are emitted inside the cipher from reset0. The common ciphertext leader forces the same unknown leading letters in all9bodies by deterministic decoding. Only the remaining old crib suffix is known at framed positionh. If F=M_a_(h-1)...M_a0 is the physical leading action, let q_eff=H^-1 F H q. The suffix is a DETACH packet plus the exact constraints H(q_eff[y0])=F(r_a0) and,forh2,H(q_eff[y1])=M_a1(r_a1). Every solution of these constraints reconstructs a preleader naming q=H^-1 F^-1 H q_eff and replays the entire leader.',
 FIRST_REDUCTION='M_a(r_a)=82 when(a+k)modA=0, otherwise(2*(-x modA)-1)mod83. Therefore x=0 gives one leading-letter class; x!=0 gives the singleton exceptional letter and the otherA-1letters. Replacing a0 inside a class and transforming the preleader deck by M_beta^-1 M_a preserves the full post-first deck, all suffix text and all ciphertext. Keep one representative per class, with multiplicitiesA or1/A-1. Forh2 enumerate every second letter after that reduction; each is reachable because the first-read card is outside the reader bank. The reduced domains are per-root1or2 choices forENCIPH_1, andAor2A forENCIPH_2; not a claim of unique leading plaintext.',
 COMMUTATION='Forced suffix bindings may run once with free effective naming before leading constraints. Each is a logical consequence of the suffix and injectivity. A contradiction rules out every leading choice at that keyword. Otherwise add the exact effective leader bindings, then rerun the same P1fixed point. Binding-consequence confluence preserves the final root set. First-contradiction anatomy is explicitly the frozen suffix-first order, not the old chronological traversal.',
 CT1020='ENCIPH_1 has the same physical extra-ciphertext-letter construction as the1020CT role, but places it at the first framed symbol (raw c1) instead of the already-dropped raw c0. Here the leading output is common in all9bodies, hence a common postleader deck;1020CT used9different c0labels and potentially9different postleader decks. It is not the same input framing and earns no independent mechanism novelty credit. ENCIPH_2 iterates the same construction twice.',
 MENU='Transport every eligible real and D1entry from frozen1013by dropping hletters of each of9cribs, stable first-occurrence deduplication by the resulting9-string tuple. Save all original indices/IDs in each merged entry. Fork topology is transported by subtractinghfrom every shared length; existing wrong menu relationships are not silently repaired.',
 ANATOMY='Count first contradictions under suffix-first canonical propagation; record framed zero-based positions by addingh. Compare each canonical keyword root to offset0 using the same reverse-body P1order and original menu. Primary descriptive verdict DEATHS_FIXED if at least half of comparable root deaths stay at the same framed position, DEATHS_MOVE if at least half shift by exactlyh; otherwise MIXED. For ENCIPH where suffix itself dies, death is shared by every leading choice. Additional leader-binding deaths are separately marked and not equated with chronological first deaths.'
)
write(R/'FRAMINGS1046.json',dict(status='PROVED_BEFORE_COUNTS',proofs=proofs,menus=rows,root_domains=formula,implementation='lf1046_roots.cpp includes pinnedP1State/actions but never calls naming search, language scoring or key emission. lf1046_checker.cpp independently uses physical forward positions and chronological unknown-leading constraints.',scope='Finite frozen menu legality only; no cipher-family exclusion.'))
clock('stage1_proofs_complete',menus=[dict(A=r['A'],h=r['h'],unique=r['unique_entries'],merged=r['merged_entries'])for r in rows],root_domains=formula)
