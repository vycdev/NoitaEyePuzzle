"""Twelve proposal screens, source failure anatomy, and exact motif exclusions."""
from m93_1126_engine import *
DESCRIPTIONS={
'EUCLID_SPLICE':('NEW','Quotient/remainder packet cuts reverse each next chunk and change the next chunk length by the remaining size; source a and two-bit k set the first divisor and final cut.','Josephus/deal/packet routes are prior (IDEAS63/88,1032); no exact dynamic Euclidean remainder-cut action found. This acts on the complete deck at every source letter, with no running scalar register.'),
'BITONIC_ROUTE':('NEW','Source bits control ascending versus descending lanes in a128-wire bitonic comparator network; omit padded sites, then apply the safe reserve deal.','Feistel, bit reversal, lacing and wire routes are prior (1103,1108,M91); comparator lane direction changes at every source letter and no chart is derived from a step codebook.'),
'TREE_ZIPPER':('NEW','Recursively visit the median-root binary tree in source-bit-selected child/root orders, then apply the safe reserve deal.','Tree routes and hierarchy are prior (M79/M90); this uses a root-to-leaf source program to rebuild a whole-deck pull permutation, with no hidden naming-map search.'),
'CHIP_AVALANCHE':('NEW','Fire two chips at a site of a cyclic83-site path and propagate a bounded avalanche; first-firing order plus untouched sites defines a lossless deck deal. Source selects the initial pile location.','M60 sandpile is credited. That internal state rides a DIFF carrier; here the chip firing computes a different full per-letter permutation and has no accumulated ring output or shared codebook chart.'),
'INTERVAL_BRAID':('NEW','Cut the deck into five unequal intervals; source factoradic digits select their order and source bits reverse selected intervals, followed by the reserve safety deal.','Columnar, block and interval transpositions are prior. This is a source-dependent signed interval-exchange action on a persistent deck, not a whole-message preprocessing menu.'),
'STABLE_EXTRACT':('NEW','Repeated stable extraction uses a growing round index and source-selected stride2..8; concatenate extracted subsequences, then apply the reserve deal.','Riffles, source-selected racks and stable sorting primitives are credited. The exact finite repeated-extraction operator on a persistent deck is absent in the focused local review. It has7distinct source actions, not27 independent ones.'),
'PALINDROMIC_DUPLEX':('EXTENSION','Compose a source-selected palindromic word of five dense reflections, then apply the reserve deal.','Dihedral/reflection recipes are prior. Reflection words reduce to one reflection before the safety wrapper, so no NEW mechanism credit.'),
'MATCH_EJECT':('EXTENSION','Source-dependent rotation followed by even/odd packet ejection and the reserve safety deal.','M78 GRAYEJECT/APERTURECLIP and M62 rack ejection; the new exact adapter is a finite extension, not a new matching idea.'),
'PREFIX_FOLD':('EXTENSION','Reverse a source-dependent prefix, retain the suffix, then the reserve safety deal.','M62 nested-prefix reverse racks are prior. This variant is screened as a complete machine and earns no general prefix-reversal novelty.'),
'TRIPLE_RACK':('EXTENSION','Split into three residue racks, rotate each by a different source multiple, concatenate and apply the reserve deal.','M66/M82 multi-rack/block actions; explicit extension.'),
'READER_EXCHANGE':('EXTENSION','Four source-indexed exchanges act on the full site list, then apply the reserve deal.','M82 SD_SWAP/FOLD4 and near-class sparse exchanges; explicit extension. The baseline is an unequal-packet deal, not an unknown two-class83-cycle deck.'),
'RESERVE_REVERSE':('EXTENSION','Source rotation followed by parity reversal, then the reserve deal.','M78/M62 cut/reflection/rack operations; explicit extension.')}

def plan():
 paths=[ROOT/'notes/IDEAS.md',ROOT/'data/research-map.json',*sorted(p for p in (ROOT/'notes').glob('*MARATHON*')if p.name!='MARATHON93_20261106.md')]
 texts={str(p.relative_to(ROOT)):p.read_text()for p in paths};stems=['glycan','tephra','nematode','foraminifer']
 hits={s:[p for p,t in texts.items()if re.search(s,t,re.I)]for s in stems};assert not any(hits.values()),hits
 write(R/'PERSONAS1126.json',dict(personas=PERSONAS,alias_stems=stems,prior_hits=hits,files=[pin(p)for p in paths],roles='Four perspectives of one executor, no subagents; exact and occupation-stem checks precede development calls.'))
 rows=[]
 for i,m in enumerate(MODELS):
  novelty,mechanism,prior=DESCRIPTIONS[m]
  rows.append(dict(id=m,design_index=i,persona=PERSONAS[i%4],novelty=novelty,mechanism=mechanism,nearest_prior=prior,key_space=dict(mechanical='k=0..3, exactly2bits',naming='sigma(x)=u*x+v mod83;u=1..82,v=0..82,6806 maps;12.732591bits',whole_keys=4*82*83,whole_bits=math.log2(4*82*83)),consumer='R83_LITERAL_CENSUS1126: scripts/m93_1126_native.cpp census mode, complete27224-key enumeration and exact nine-body inverse; every source letter has one distinct reader. No passage equations or language pruning.',transport='For a true copy entering decksDi,Dj, both copies pull the SAME site path under the public per-letter actions. Dj o inverse(Di) is a full glyph bijection mapping every copied output at any nonzero positional offset. Accidental detected windows are not promoted to source equations.',admission='All frozen1054facts in two development parents; UNARY_SCREEN1100 per all4mechanical keys; zero doubles by safe reserve pull, all83 and near-flat measured. Certified ring cores have no transferable chart/reset/step axioms here.',prohibited_class_separation='No scalar register, no output chart, no hidden letter-to-action map, no tick count and no form menu. Actions are public whole-deck deals with7..27source branches. Any sparse/commutative alias is disclosed in normalization.'))
 write(R/'PROPOSAL_PLAN1126.json',dict(before_development_calls=True,rows=rows,count=len(rows),new=sum(r['novelty']=='NEW'for r in rows),class_inversion='Generic finite affine-naming permutation-deck decoder built before catalogue trials. Current scope enumerates27224paid keys, not arbitrary83!naming.',stage1_sources=['generated/m91w1117/books/TRAIN11.txt','generated/m91w1117/books/TRAIN84.txt'],source_status='Known reused training prose for engineering screens only; no freshness or gate credit.',source_seed='1126010000+100*d+case',key_seed='1126020000+100*d+case',join_cap=10000,admit_at_most=5,admission_order=MODELS,strict_nulls='Inherited1084law, no infeasible-null redraw. Stage1 source failure is recorded, not counted as an empty decode or class exclusion.'))
 write(R/'SOUNDNESS1126.md', '') if False else None
 (R/'CLASS_INVERSION1126.md').write_text('''# Class inversion before the catalogue

The state is an83-card permutation D, with readers0..26. A public source-specific pull permutation U_a updates Dnew[x]=D[U_a[x]] after emitting D[a]. The safety wrapper sends every reader into the56-site complement, so a consecutive emission cannot repeat the just-emitted card. Reader injectivity makes inverse decoding deterministic for a supplied key. Enumerating the four mechanical k values and all82*83 affine reset names enumerates the complete declared class; rejecting any observed glyph outside the current reader image is exact. A complete key is replayed for every body, with a common reset and all source names fixed toA27. No source-language or copy inference is needed.

For a copied word and its full two entering decks, the right-composition of every subsequent action is identical. Thus Dj*Di^-1 maps the entire copied glyph sequence, even at a nonzero local-clock offset. It need not be a scalar translation, nor a global automorphism of any inferred ciphertext graph. A detector hit alone is no proof of this premise.

The1100existential F screen computes the exact set of initial-card origins that can appear at each clock, via single-coordinate dynamic programming over all source letters. Correlations between sites are not needed for this one-output existential property. An intersection at consecutive clocks allows independently chosen bodies/source paths and any injective names. Empty all intersections is a model-level F exclusion, even for arbitrary naming. It does not by itself satisfy the shared-opening tree or the complete Eye facts.

The241certified ring-core facts are physical adjacent-glyph observations with old chart-context annotations. These machines have no such charts or scalar state, so old UNSAT conclusions cannot transfer. Each nonloop edge alone is satisfiable: choose any legal two emitted origins s!=t and the unique affine map sending them to the observed two distinct glyphs. Any loop edge is forbidden by the no-double theorem. Simultaneous historical edge constraints lack the chronological deck paths needed for this consumer and are not misrepresented as an exact union test.
''')
 checkpoint('stage1 freeze twelve proposals and generic decoder before development screens')
 return rows

def normalization(m):
 tables=[actions(m,k)for k in range(4)];digests=[hashlib.sha256(json.dumps(t).encode()).hexdigest()for t in tables]
 support=[];qcycles=[]
 for T in tables:
  inv=[0]*83
  for x,y in enumerate(T[0]):inv[y]=x
  qs=[tuple(T[a][inv[x]]for x in range(83))for a in range(1,27)]
  support.append([min(sum(x!=y for x,y in enumerate(q))for q in qs),max(sum(x!=y for x,y in enumerate(q))for q in qs)])
  qcycles.append([cycles(T[0]),len(set(T))])
 return dict(action_digests=digests,baseline_cycles_and_distinct_actions=qcycles,quotient_support_range=support,alias_qualification='Free naming gauge not assumed: naming is only affine. PALINDROMIC_DUPLEX reflection reduction disclosed. STABLE_EXTRACT has7distinct actions. Sparse exchange proposals are extensions, not NEW. No unknown binary class map is fitted.')

def main():
 clock('stage1_before');rows=plan();core=read(ROOT/'results/derive_1125_20261106/CORE_INPUTS1125.json')
 loops=[f for f in core['union_facts']if f['edge'][0]==f['edge'][1]]
 write(R/'CORE_APPLICABILITY1126.json',dict(inventory=pin(ROOT/'results/derive_1125_20261106/CORE_INPUTS1125.json'),facts=241,loops=loops,nonloop_facts=241-len(loops),status='PHYSICAL_FACTS_PINNED_OLD_AXIOMS_NOT_APPLICABLE',reason='Dynamic whole-deck paths cannot be recovered from the old ring chart-context annotations. Every nonloop fact individually has an affine-naming witness. No claim that individual feasibility proves joint feasibility. Old UNSAT verdicts and reset-free conclusions are not transferred.'))
 corpus=[(ROOT/f'generated/m91w1117/books/TRAIN{b}.txt').read_text().strip()for b in [11,84]]
 out=[]
 for i,r in enumerate(rows):
  m=r['id'];clock('stage1_proposal_before',model=m);r['normalization']=normalization(m);r['unary']=[dict(key=k,**unary(m,k))for k in range(4)];r['cases']=[]
  if not any(s['admits_F']for s in r['unary']):
   r.update(status='REJECT_UNARY_F',killing_facts=['UNARY_SCREEN1100:F impossible for every mechanical key'],admitted=False)
  else:
   for case,cp in enumerate(corpus):
    seed=1126010000+100*i+case;rng=random.Random(1126020000+100*i+case);key=[rng.randrange(4),rng.randrange(1,83),rng.randrange(83)]
    o,prov,copies=source_join(m,key,seed,cp,f'dev_{m}_{case}');pt=o['plaintext'];ct=encode(m,key,pt);ms,det=measures(ct,copies);f=facts(ms)
    # Every single emission of the current supplied-key development packet is
    # inversely replayed. This is engineering evidence, never owner-gate credit.
    exact=decode(m,key,ct)==pt;assert exact
    inv=['lengths','forks','mask49','no_doubles','labels','flat','non_identity','detected','merged','closures','noncommuting']
    checks={k:f[k]for k in inv};checks['joined_source']=o['status']=='PASS';checks['true_copy_recovery']=f['copies'];checks['supplied_key_inverse']=exact
    artifact=G/f'answers/dev_{m}_{case}.json';write(artifact,dict(model=m,case=case,seed=seed,key=key,plaintext=pt,ciphertext=ct,provenance=prov,metrics=ms,checks=checks))
    r['cases'].append(dict(case=case,seed=seed,key=key,source_status=o['status'],source_attempts=o.get('attempts'),metrics=ms,checks=checks,failing=[k for k,v in checks.items()if not v],artifact=pin(artifact)))
   failing=sorted(set(k for c in r['cases']for k in c['failing']));r['killing_facts']=failing;r['admitted']=not failing;r['status']='ADMITTED'if r['admitted']else'REJECT_1054_OR_SOURCE'
  out.append(r);write(R/'PROPOSALS1126.json',dict(rows=out,count=len(out),new=sum(v['novelty']=='NEW'for v in out),admitted=[v['id']for v in out if v['admitted']],Eye_imports=0))
  print('SCREEN',m,r['status'],r['killing_facts'],flush=True);clock('stage1_proposal_complete',model=m,status=r['status'])
 admitted=[r['id']for r in out if r['admitted']][:5]
 for r in out:
  if r['admitted']and r['id']not in admitted:r.update(admitted=False,status='DEFER_ADMISSION_CAP')
 write(R/'PROPOSALS1126.json',dict(rows=out,count=len(out),new=sum(v['novelty']=='NEW'for v in out),admitted=admitted,verdict='ADMITTED'if admitted else'MARATHON93_NONE',Eye_imports=0,claim='Development rejection is for this frozen source/framing/admission contract; source caps are not UNSAT and do not exclude the general mechanism. PREFIX_FOLD has a separate exact F exclusion.'))
 clock('stage1_complete',proposals=len(out),admitted=admitted);checkpoint('stage1 ordered labelling invariant screens and rejection anatomy')
if __name__=='__main__':main()
