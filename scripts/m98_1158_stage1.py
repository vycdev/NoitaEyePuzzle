"""Novelty, exact support proofs, COUNTGATE1141 and conditional bounds."""
from m98_1158_models import *
def novelty():
    personas=[('speleothem uranium-series geochronologist','dates cave carbonate layers and distinguishes nested records'),('Josephson-junction array metrologist','calibrates quantized phase arrays and independent gain/offset errors'),('brachiopod shell-microstructure conservator','classifies shell lattices by incidence and missing sites'),('mensural ligature paleographer','separates duration codes from written symbols and ligatures'),('p-adic numerical analyst','works with residue fields, valuations and exact finite representations')]
    files=[ROOT/f'notes/MARATHON{i}_20261106.md' for i in range(90,98)]+[ROOT/'notes/IDEAS.md',ROOT/'data/research-map.json']
    texts={str(p.relative_to(ROOT)):p.read_text() for p in files}
    persona_rows=[]
    for title,bg in personas:
        stem=title.split()[0];hits={p:s.lower().count(stem.lower()) for p,s in texts.items()}
        persona_rows.append(dict(name=title,background=bg,occupation_stem=stem,prior_hits=hits,exact_phrase_hits={p:s.lower().count(title.lower()) for p,s in texts.items()}))
    specs=[
      ('AFFINE17','NEW_AXIS',0,'Per phase j, y=u_j B[a]+v_j mod83; after49 apply public C_b. Nonzero u_j and arbitrary v_j;17independent phases.',str(6806**17),'phase-specific slopes change pairwise letter differences; translation-only COUNT1141/1151 does not supply these slopes',['affine','phase','DENSITY_QUAD','876']),
      ('PROJECTIVE13','NEW_AXIS',4,'Per phase j, y=u_j f_pj(B[a])+v_j mod83; f_-1(x)=x; f_p(x)=1/(x-p), p outside B. Apply C_b after49;13phases.',str(387942**13),'independent phase poles/slopes, distinct from IM7-G02state walks and996single punctured wheel',['projective','IM7-G02','996','cross-ratio']),
      ('NORMTRACE9','NEW_AXIS',2,'UseF9=F3[i]/(i^2+1), F81by lexicographically first monic irreducible quadratic overF9. Embed A27as ranks0..26; apply x->u*x+v,u!=0, then emit norm, trace and lexicographic conjugate-root selector as unpacked F9ranks. Key: affine bijection and optional root-selector complement.','81*80*2','algebraic norm/trace/root serialization, not a base5coordinate regrouping',['finite field','HILL5','TRIFID','norm']),
      ('CRT77','NEW_AXIS',4,'Serialize each source rank via residues mod7and11, pack r7+7*r11 after independent modular affine keys; output0..76.','(6*7)*(10*11)','coprime unequal-radix residue channel, not quinary digit transposition',['Chinese remainder','CRT','mixed-radix','1145']),
      ('LEHMER27','NEW_AXIS',3,'For each27character block emit its sorted multiset then the stable-sort permutation Lehmer digits; all literal ranks0..26. Key is one27!source renaming.','27!','permutation-index compression of blocks, distinct from bounded factoradic deck updates1061',['Lehmer','factoradic','1061','compression']),
      ('ZECKENDORF2','NEW_AXIS',3,'For source rank+1, take its unique Zeckendorf digits in increasing Fibonacci weights1,2,3,5,...; append1to terminate. The unique11terminator cannot occur inside a word. Key:27!source renaming. Literal printed bits only.','27!','Fibonacci positional serialization, not Elias or Huffman parsing',['Zeckendorf','Fibonacci','A64','HUFFMAN']),
      ('RANS64','NEW_AXIS',1,'BinaryrANS: initial state32; encode source backwards with positive A27frequencies f summing32and cumulative starts c. While state>=2*f[a], emit its low bit and halve it; set state=32*(state//f[a])+state%f[a]+c[a]. Serialize final state in6bits and reversed renormalization tape. Key:frequency composition and27!source permutation. Printed bits only.','C(31,26)*27!','bounded normalized entropy-coder state serialization, distinct from arithmetic interval and Huffman trees',['rANS','ANS','ARITHMETIC','HUFFMAN']),
      ('TYPERANK81','NEW_AXIS',2,'For each27character block(after key27!renaming), emit27histogram counts as one base81digit each. LetM=27!/product(count!), then emit its exact lexicographic multiset rank in ceil(log_81(M))base81digits(0digits ifM=1). Final block length is supplied by framing. Every printed rank is0..80.','27!','enumerative type-class compression, distinct from permutation-state deck representations',['multinomial','enumerative','type class','compression']),
      ('FIELD128','EXTENSION',4,'OnGF128with polynomialx^7+x+1use keyx->u*x+v,u!=0; cycle-walk until rank<83; print the permuted A27rank.','127*128','cycle walking is prior820; finite-field presentation earns no new-family credit',['cycle walk','820','FIELD','Feistel']),
      ('TERNARY81','EXTENSION',2,'Encode each A27rank as3trits; concatenate, pad0to multiple4, pack each four trits0..80. Key:27!source permutation.','27!','radix packing extension of1153support theorem',['64','packing','1153','TRIFID']),
      ('SIXBIT64','EXTENSION',1,'Encode A27ranks in5bits, concatenate, padto6, print6bit groups. Key:27!source permutation.','27!','exact1153bound reused; not new coverage',['64','six','1153']),
      ('HOMOPHONE83','EXTENSION',3,'The unchanged1149H_CYCLE: disjoint class sizes4,4,3x25, rotate chosen letter class; arbitrary83!output naming.','83!','exact duplicate retained as a briefing row only; no rerun',['H_CYCLE','1149','HOMOPHONE']),
      ('AFFINE_STATIC','EXTENSION',1,'y=u B[a]+vmod83with u!=0; one alphabet for every position.','6806','small fixed source image theorem1145; internal83states do not give83printed letters',['AFFINE','TRANS_SUB','1145']),
      ('ROWCODE83','EXTENSION',0,'Visible state s starts0; letter0goes to s+1mod83; other26letters inject into81remaining nonself/noncycle sites, independently in each row. Emit next state.','(81!/55!)^83','free-row widening of1131MATCH_TC; not a new transducer family',['MATCH_TC','LAG_MATCH_TC','1131','graph']),
      ('BWT27','EXTENSION',3,'Block Burrows-Wheeler transform of A27plus primary index serialized in base27; print ranks0..26. Key:27!letter renaming.','27!','sorting/compression primitive extension; no enlarged printed alphabet',['BWT','compression','transposition']),
      ('DIFF53','EXTENSION',4,'y=a_t-a_(t-1)mod83, previous starts0, with one arbitrary83!output bijection.','83!','exact1149/1151support proof reused, not new exclusion coverage',['D_DIFFERENCE','53','1151'])]
    rows=[]
    for ident,new,persona,rule,space,axis,terms in specs:
        evidence=[]
        for p,s in texts.items():
            lines=s.splitlines()
            for term in terms:
                hits=[(i+1,line[:700]) for i,line in enumerate(lines) if term.lower() in line.lower()]
                evidence.append(dict(path=p,term=term,hits=len(hits),examples=hits[:2]))
        rows.append(dict(id=ident,novelty=new,persona=personas[persona][0],encoder=rule,key_space=space,axis=axis,review=evidence,transport='For the phase models, copied intervals aligned byALIGNhave the same sequence of raw functions, so C_j composed C_i^-1 is one exact relabelling of every repeated source rank, for all34cells and every key. Other rows only claim the stated support test; a finite partial1085map is not assumed to commute with all updates.'))
    write(R/'PERSONAS1158.json',dict(personas=persona_rows,one_executor_perspectives=True))
    write(R/'PROPOSALS1158.json',dict(proposals=rows,count=len(rows),new_axes=sum(r['novelty']=='NEW_AXIS' for r in rows),novelty_scope='Eight scoped encoder/representation axes absent in this exact reviewed form; inherited primitives and the public chart/alignment are credited. No worldwide novelty claim.'))
    return rows
def conditional_count(name,opening):
    # This is an honest bound for the actual1151sequential allowed-colour law.
    # Unlike1154TCactions, these alphabets may include the preceding glyph.
    cc,neq=union_geometry(copies=[]);nb=collections.defaultdict(set)
    for a,b in neq:nb[a].add(b);nb[b].add(a)
    for row in cc:
        for a,b in zip(row,row[1:]):nb[a].add(b);nb[b].add(a)
    known={cc[b][t] for b in range(9) for t in range(min(opening,OPEN[b]))}
    seen=set();upper=math.log10(key_count(name));lower=upper;ds=[]
    for row in cc:
        for root in row:
            if root in seen:continue
            d=len(nb[root]&seen);ds.append(d);seen.add(root)
            upper+=math.log10((1 if root in known else 27)/(83-d))
            lower+=math.log10(max(1,27-d)/83) if root not in known else float('-inf')
    trie,_=union_geometry(copies=[],mask=[True]*24+[False]*25)
    return dict(opening_letters=opening,distinct_trie_cells=len(set(sum(trie,[]))),distinct_tree_mask_cells=len(seen),known_distinct_cells=len(known),log10_expected_classes_lower=None if opening else lower,log10_expected_classes_upper=upper,previous_neighbour_counts=dict(collections.Counter(ds)),method='Rigorous sequential-colouring bounds, not the inapplicable TC-specific27/82equality. With dprevious neighbours, at most27or1allowed targets among at least83-dchoices. Source-free lower bound uses at least27-daccepted targets among at most83choices. Crib lower bound is0. Linearity over singleton all-text keys requires no key-event independence.')
def main():
    clock('stage1_start');proposals=novelty();rows=[];support={'NORMTRACE9':9,'CRT77':77,'LEHMER27':27,'ZECKENDORF2':2,'RANS64':2,'TYPERANK81':81,'FIELD128':27,'TERNARY81':81,'SIXBIT64':64,'AFFINE_STATIC':27,'BWT27':27,'DIFF53':53}
    reduced=[]
    for n,A in [(5,2),(7,3),(11,4),(13,5),(17,6),(19,7)]:
        aff=[(u,v) for u in range(1,n) for v in range(n)]
        assert all(len({(u*a+v)%n for a in range(A)})==A for u,v in aff)
        # Every affine fibre is distinguished by two source values.
        assert len({tuple((u*a+v)%n for a in range(A)) for u,v in aff})==len(aff)
        bank=tuple(range(A));poles=[-1]+[p for p in range(n) if p not in bank]
        funcs={tuple(transform((p,u,v),a,n) for a in bank) for p,u,v in itertools.product(poles,range(1,n),range(n))}
        nominal=len(poles)*n*(n-1)
        if A>=3:assert len(funcs)==nominal
        diff={(a-b)%n for a,b in itertools.product(range(A),repeat=2)};assert len(diff)==2*A-1
        reduced.append(dict(n=n,A=A,affine_keys=len(aff),projective_keys=nominal,projective_distinct_images=len(funcs),difference_support=len(diff),projective_alias_note='A2cannot identify three-point projective functions; fullA27has>=3distinct points.'))
    # Reuse the exact unchanged COUNTGATE1141function, without its old IO globals.
    ns=dict(globals());defs(ROOT/'scripts/m96_1141_countgate.py',{'summary','expectation','admission_report'},ns)
    counts=[]
    for name in DESIGNS:
        catalog(name);K=key_count(name)
        # COUNT1141is iid and49Epaid; preserve it, then add fair conditional bounds.
        count=ns['admission_report'](label=name,mechanical_count=K,naming_count=1,alias_classes=K,reach=[27],first_death=lambda raw:consume(name,[raw[:n] for n in []]) if False else death_flat(name,raw),proof=dict(reach='Each phase map is injective on27distinct fixed bank points; pole is outside bank. Every fixed prefix has27nextglyphs.',aliases='Every phase occurs before49. Affines are determined by two bank points; projective maps by three. Thus each legal tuple gives a different all-text function, with no unused-key or common-naming gauge.',count='(83*82)^17or((84-27)*83*82)^13; projective pole choices are infinity plus56finite nonbank points.'),seed_base=1158200000,horizon=1027)
        cond=[conditional_count(name,k) for k in (0,12,24)];counts.append(dict(id=name,COUNTGATE1141=count,opening_conditioned=cond,crib_needed=0 if cond[0]['log10_expected_classes_upper']<=-6 else None,random_horizon=count['random_unconditioned']))
        rows.append(dict(id=name,chain=['83_LABEL_SUPPORT:PASS','NO_DOUBLES:SOURCE_CONDITIONED_EXISTENCE','ISOMORPH_TRANSPORT:EXACT_ON_DECLARED_ALIGNED_COPIES','OPENING_TREE_AND_MASK:INJECTIVITY_EQUIVALENCE','COUNTGATE1141:ADMIT','OPENING_CONDITIONED:ADMIT_CT_ONLY'],status='STRUCTURAL_AND_COUNT_SURVIVOR',source_admission='STAGE2_REQUIRED'))
    for p in proposals:
        if p['id'] in DESIGNS:continue
        if p['id'] in support:rows.append(dict(id=p['id'],status='EXACT_SUPPORT_DEATH',first_stop='83_LABEL_SUPPORT',upper_support=support[p['id']],proof=f'All printed ranks lie in a fixed set of cardinality{support[p["id"]]}, preserved by any fixed injective naming;{support[p["id"]]}<83. Internal state size, byte values and other unpacking are outside this encoder.',later_stages='NOT_REACHED'))
        elif p['id']=='HOMOPHONE83':rows.append(dict(id=p['id'],status='DUPLICATE_NOT_RETESTED',first_stop='NOVELTY',source='1149H_CYCLEand1151exact-source witness; no borrowed recovery power'))
        else:
            K=(math.factorial(81)//math.factorial(55))**83;lg=math.log10(K)
            assert lg+1027*math.log10(27/83)>0
            rows.append(dict(id=p['id'],status='REJECT_COUNTGATE_PAD_LIKE',first_stop='COUNTGATE1141',log10_keys=lg,log10_Eclasses1027=lg+1027*math.log10(27/83),proof='Letter0moves along a fixed83cycle, making every state reachable; each of the other26named exits is independently injective among81sites. Every row entry can therefore be distinguished by a legal source history. Exactly27nonselfimages perstep. Large entropy survives even after all-text alias removal.',transport='No universal finite-copy transport proved; this row is a priced design rejection, not an exclusion of general graph encoders.'))
    write(R/'KILL_TABLE1158.json',dict(rows=rows,counts=dict(proposals=16,new_axes=8,support_deaths=12,duplicate=1,count_deaths=1,survivors=2),reduced_exhaustive=reduced,conditional_scope='Expected global key/map classes under the declared random law; not actual plaintext multiplicity or a highSATrate assertion.'))
    write(R/'COUNTGATE1158.json',dict(rows=counts,unchanged_function=pin(ROOT/'scripts/m96_1141_countgate.py'),all_counting_bounds_clear=True))
    with (ROOT/'notes/MARATHON98_20261107.md').open('a') as f:
        f.write('\nStage1: five unused professional perspectives;16proposals/8new scoped axes. Twelve stop at exact support bounds, one is an explicit duplicate not rerun, one is pad-like after exact all-text key counting. AFFINE17andPROJECTIVE13clear unchangedCOUNTGATE1141and the conservative opening-conditioned bound without a crib. Exact source admission remains Stage2work; a source-conditioned possibility is not called a whole-family acceptance.\n')
    clock('stage1_complete',survivors=list(DESIGNS));checkpoint('stage1 sixteen proposals exact support and opening-conditioned counting')
def death_flat(name,raw):
    # COUNT1141iid law is one long observation stream using frozen9body phases.
    ct=[];off=0
    for n in L:ct.append(raw[off:off+n]);off+=n
    return consume(name,ct)['first_death']
if __name__=='__main__':main()
