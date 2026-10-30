from common737 import *
import re

clock('stage1_before')
G.mkdir(exist_ok=True)
for name in ('tmp','cache'): (G/name).mkdir(exist_ok=True)
save('START.json',dict(step=737,lane=2,start_utc=START.isoformat(),cap_seconds=CAP,delivery_reserve_seconds=RESERVE,namespace=737000000,python=PY,workers=1,clock='UTC elapsed conservatively charged as awake on owner-described nonsleeping Mac',owned=['results/marathon36_20261030/','notes/MARATHON36_20261030.md','notes/pending/step737_IDEAS_ROWS.md'],forbidden=['raw Eye inputs','private fixture','running step727/735/736 notes/results','shared ledger/map/README/AGENTS writes'],authorization='Owner/orchestrator step737; standing authorization in AGENTS.md'))
P='Sterilization autoclave cycle engineer'
Q='Bat echolocation gap analyst'
R='Sabre fencing simultaneity referee'
S='Superconducting flux-loop technician'
cat=[]
def add(id,persona,gap,rule,new,prior,novelty,late,map_,settling,key,rank):
    cat.append(dict(id=id,persona=persona,predicted_gap_spectrum=gap,rule=rule,scoped_new=new,nearest_IDEAS_rows=prior,novelty_reason=novelty,lateness_purchase=late,passage_preservation=map_,covariance=settling,key_law=key,rank=rank,post_hoc=True,inferred_key_bits=0))
K='K = S(R) x S(R-complement), R=0..A-1. D0 uniform S_N; all indicated K tables independent uniform, with explicitly fixed identity entries. This is a full finite mathematical law, not a claim about a 32-bit PRNG image.'
gap='Identity content tables have positive probability: U=C, C(x)=x+floor(N/2). At N83, A27/30, gaps 3,5,7,9,11 impossible; gap 2j has iid-uniform equality probability (A-j)/A^2, j1..6. Omega=0 for this support key. Other keys: exact finite-state transfer formula in THEORY; no natural mean predicted.'
add('FRAME_IDLE',P,'During a nonclosing frame, repeated input emits the same label at every gap, including gap1; an update-only-at-close deck cannot forbid adjacent aa.',
    'Emit D[a]. Maintain u in Z3, add a mod3; only a=0 closes, applying D<-D T_u and resetting u=0. No transport between closes.',False,
    ['IM13-PD','IM23-DB8','650-BATCH'],'Literal content-close version of the old batch primitive; conservative extension.',
    'A fork is held until a closing0.','Common right actions resume after a common close.','Conditional s=first common0 position+1; identity tables give s0. No uniform delimiter wait bound.',K+' T0=I; T1,T2 uniform K.',0)
add('FRAME_SUM',P,gap,
    'Emit D[a]. Add a to u mod3. On a=0 set V=T_u and reset u=0; otherwise V=I. Every tick D<-D C V.',True,
    ['IM13-PD','650-BATCH','710-PAIR_CAGE'],'Content-delimited scalar debt with immediate safe transport and a single content commit, rather than fixed-phase batches or oldest-letter writes.',
    'Nonclosing letters accumulate without a content tape; only the close releases their fork.','After a common close, accumulator agrees and subsequent right actions agree.','Conditional s=first common0 position+1; no uniform finite bound for the full key support (lasso proof in THEORY).',K+' u0=0; T0=I; T1,T2 uniform K.',80)
add('FRAME_PRODUCT',P,gap,
    'Emit D[a]. For nonzero a, Q<-Q P_a, V=I. For a=0, V=Q then reset Q=I. Every tick D<-D C V.',True,
    ['IM13-PD','IM23-DB8','IM18-DT'],'An ordered noncommuting frame product released at a content delimiter; distinct from scalar aggregate signatures and fixed-period release.',
    'The entire ordered frame action is withheld until its delimiter.','A shared delimiter clears the pending group element; later right actions agree.','Conditional s=first common0 position+1; no uniform finite bound in full support.',K+' Q0=I; P0=I; other P_a uniform K.',70)
add('SUFFIX_SHUTTER',Q,gap,
    'Keep h=(last3 letters), initially000. Emit D[a]. If a=0 choose V=T_(h0+2h1+h2+a mod3), otherwise I. D<-D C V; shift h and append a.',True,
    ['IM16-AC3','IM18-DT','710-PAIR_CAGE'],'Finite sliding content shutter, with no absolute batch phase or unbounded frame debt; distinct concrete trigger and checksum law.',
    'A changed letter only influences a content action if a closing0 arrives before its three-letter expiry.','After3 shared letters h agrees; all subsequent right actions agree.','s<=3 for arbitrary prefix lengths and phases.',K+' T0=I; T1,T2 uniform K.',100)
add('DESCENT_SHUTTER',Q,gap,
    'Keep previous input h, h0=0. Emit D[a]; use V=T_h,a if h>a and V=I otherwise. D<-D C V; h<-a.',False,
    ['710-PAIR_CAGE','IM31-PAIR_STAMP'],'A gated sublaw of the existing ordered-pair cage; do not count sparse table entries as a new cipher principle.',
    'Only descending pairs activate a content disturbance.','One shared input synchronizes the previous-letter register.','s<=1.',K+' Independent T_h,a only for h>a.',60)
add('TWO_BANK_INVOLUTION',Q,'All keys alternate two fixed disjoint output banks. All odd gaps impossible, even gaps can return; Omega=0. Identity tapes give iid probability1/A at every even gap.',
    'X=even sites0..N-3, Y=odd sites1..N-2; H swaps each neighboring pair and fixes N-1. Emit D[2a], then D<-D H T_a; T preserves X,Y and spare.',False,
    ['650-BATCH','IM32-RESERVOIR82'],'Known bank-avoidance mechanism with involution transport, catalogued as an extension and used only as a structural comparison.',
    'Alternation prevents immediate and odd-gap returns.','Fixed current-letter right actions preserve one label map immediately.','s0.',
    'D0 uniform S_N; T0=I; other T_a independent uniform S_X x S_Y; spare fixed; A<=(N-1)/2.',0)
add('LEFT_CYCLIC',R,'No compulsory parity or gap-zero signature under arbitrary D. Exact toy counts scheduled. A legal D cancels the safe right shift on00 and creates a gap1 equality.',
    'Emit D[a], then D<-L_a D C T_a, where L_a(y)=y+a+1 modN acts on labels.',True,
    ['IP198-theory','IM16-PR','710-PAIR_HINGE'],'A genuine two-sided label/site update with left group C_N, not a right chart conjugation.',
    'Left and right disturbances might cancel after longer forks.','Requires reachable relative label maps to centralize the common left-action subgroup, rather than automatic right-action covariance.',
    'Exact full-state condition sigma_next=L_a sigma L_a^-1. s0 if sigma centralizes every future L_a. No general finite-s claim; output witness enumeration is report-only.',K+' T0=I; other T_a uniform K.',50)
add('LEFT_DIHEDRAL',R,'No compulsory parity or fixed gap residue under arbitrary D. Exact toy counts scheduled. A reflection can cancel the safe right shift and make00 a double.',
    'Emit D[a], then D<-L_a D C T_a, where L_a(y)=a-y modN; left group is contained in D_N.',True,
    ['IP198-theory','IM16-NS','IM16-PR'],'Noncommuting left reflections coupled to safe right actions; distinct C_N versus D_N covariance restrictions.',
    'Paired reflections cancel their left rotation when alternating content sums match.','Same centralizer condition; small left group does not itself grant a fixed relabelling.',
    'sigma_next=L_a sigma L_a^-1; s0 if sigma centralizes generated future left subgroup. No unproved universal settling claim.',K+' T0=I; other T_a uniform K.',40)
add('CONJUGATE_ONLY',R,'Identity initial deck stays identity, so constant letters repeat at every gap including1. Other initial decks: exact toy counts.',
    'Emit D[a], then D<-L_a D L_a^-1, L_a is translation by a+1 on labels and sites.',False,
    ['710-PAIR_GAUGE','IP198-theory','slot-gauge'],'A chart/conjugation extension, not a new state dimension.',
    'The conjugation product may cancel on aggregate-equal forks.','Full-state relative maps are conjugated by common L; centralizer is needed.','Same conjugation condition as LEFT_CYCLIC; s0 on the identity-deck sublaw, otherwise conditional.',
    'D0 uniform S_N; L_a public fixed translations; identity deck has positive mass1/N!.',0)
add('CENTRAL_TRANSLATIONS',S,'Exact cyclic wheel: gap2j probability(A-j)/A^2 under iid letters; native odd gaps3..11 impossible, Omega=0.',
    'Restrict D_q(x)=x+q modN. Left translation a+1 and right translation floor(N/2)-a-1 give D_next=D_(q+floor(N/2)). Emit D_q(a).',False,
    ['IM28-SUM83','710-DIGIT_MOD83','IP198-theory'],'The centralizing restriction repairs two-sided covariance by collapsing to an old scalar wheel; exact alias.',
    'No content-dependent relative fork at all; this loses the intended late-return lever.','All translations commute.','s0.',
    'q0 uniform Z_N; no action key; arbitrary full-permutation naming is not permitted in this restricted two-sided law.',0)
add('THREE_BANK_TURNSTILE',S,'Three disjoint phase banks imply equalities only at gaps divisible by3. iid probability1/A at those gaps; native raw expected Omega=(1000+946)/(1000+973+946+919)=1946/3838, about.507.',
    'Static deck D, phase p0=0. Emit D[p*A+a], then p<-p+1 mod3. Requires three disjoint A-site banks in N sites; unused sites stay unused.',False,
    ['IM16-AC3','IM28-TAB83','650-BATCH'],'A three-phase disjoint-bank extension; the FI30 packing constraint must be checked, not silently reduced.',
    'First possible recurrence is gap3.','Relative phase is a fixed bank rotation; static deck maps remain fixed.','s0 for legal3A<=N, for any starting phases.',
    'D uniform S_N; public phase0 reset; law required at both A27 and A30 at N83.',10)
add('CAGE_COMMUTATOR',S,gap,
    'P0=I, other P_a in K. Keep h0=0. Emit D[a]; V=P_h^-1 P_a^-1 P_h P_a; D<-D C V; h<-a.',True,
    ['710-PAIR_HINGE','IM16-AC3','IM29-BRAID'],'A commutator action has exact diagonal identity and reciprocal group structure, unlike independent pair tables or a single conjugated letter tape.',
    'A differing adjacent context can induce a group commutator, while constant contexts carry only transport.','After one shared letter both contexts and common right commutators agree.','s<=1.',K+' P0=I; P_a independent uniform K for a>0.',90)
assert len(cat)==12 and sum(r['scoped_new'] for r in cat)==6
save('CATALOG.json',cat)
contexts=['notes/MARATHON35_20261030.md','results/marathon35_20261030/THEORY.md','notes/CONTENT_CLOCK_DOSE_V2_20261030.md','results/content_clock_dose_v2_20261030/MAIN_SUPPLEMENT.md','notes/GAP_SELECTION_OPENING_DEDUP_20261030.md','results/marathon34_20261030/THEORY.md','results/marathon33_20261030/THEORY.md','notes/ISOMORPH_PRESERVATION_THEORY_20261029.md','notes/IDEAS.md','data/research-map.json','AGENTS.md']
pins=[committed(ROOT/p) for p in contexts]
ledger=(ROOT/'notes/IDEAS.md').read_text()
allowed='\n'.join(l for l in ledger.splitlines() if not re.search(r'(?<!\d)(727|735|736)(?!\d)',l))
prior={}
for row in cat:
    for term in row['nearest_IDEAS_rows']:
        if term in prior:continue
        terms=[term,term.split('-',1)[-1]] if term.startswith(('650-','710-')) else [term]
        matches=[dict(line=i+1,text=l) for i,l in enumerate(ledger.splitlines()) if any(t in l for t in terms) and not re.search(r'(?<!\d)(727|735|736)(?!\d)',l)]
        assert matches,term
        # Prefer the actual named prior row, retaining exact excerpts.
        direct=[x for x in matches if re.search(r'/\s*'+re.escape(term)+r'\s*\|',x['text'])]
        prior[term]=(direct or matches)[:2]
personas=[P,Q,R,S]
persona_files=[]
for p in sorted((ROOT/'notes').glob('MARATHON*_20261030.md')):
    if not re.match(r'MARATHON(2[6-9]|3[0-5])_',p.name):continue
    text=p.read_text()
    for persona in personas:assert persona.lower() not in text.lower(),(p,persona)
    persona_files.append(committed(p))
for persona in personas:assert persona.lower() not in allowed.lower()
mp=load(ROOT/'data/research-map.json')
routes=[dict(id=n['id'],title=n['title'],status=n['status']) for n in mp['nodes'] if n['kind']=='route']
save('AUTHENTICATION.json',dict(status='PASS',commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),files=pins,persona_review=persona_files,input_authentication_precedes_toys=True,eye_files_read=0,raw_inputs_read=0))
save('NOVELTY.json',dict(status='REVIEWED',proposals=12,new_scoped=6,personas=personas,scope='Concrete programs absent as such from reviewed ledger/map; no worldwide novelty or new abstract family claim. Personas are one executor perspectives, no agents.',nearest_rows=prior,map_routes=routes,forbidden_running_steps='No notes/results of727,735,736 used. Their ledger rows excluded from review excerpts.'))
protocol=dict(step=737,namespace=737000000,one_worker=True,synthetic_only=True,post_hoc_model_selection=True,exposed_before_freeze=dict(T=[363,111,252],S2=66,S2_opportunities=1152,E8=.227,body_lengths=[98,102,117,101,136,123,118,119,113],opening_depths=[2,5,9,20,24],occupancy_numerators=[4,11,17,34,17],occupancy_denominators=[144,144,288,576,1152],exact_mask='24=,4!=,4=,4!=,13=',gaps2_12=[5,9,26,11,12,12,11,18,11,10,7],O=60,V=72,Omega='5/11',historical_K0_Omega=.448,historical_R63_Omega=.054,historical_WF11_Omega=.031),
    source_cohort_rule='Only if Stage2 admits an arm: copy pinned661/632 factories into own path, complete Stage3 before any natural group;256 paired pilot with64 nulls; fixed2048 main with512 nulls; no arm refill.',
    theory_gap_quantifier='As expressly requested: kill if a proved odd-gap rate is below one quarter of even at any legal key with positive probability in the stated full finite law. All-identity table events count, however rare. This is an existential protocol kill, not a claim that all keys are incompatible.',
    theory_kills=['INVALID_CHANNEL if read bank is not injective/in83 labels at EN27 or FI30','NO_DOUBLE_KILL for a single legal key and legal adjacent word yielding equal outputs','THEORY_GAP_KILL for the stated support-key gap condition','ALIAS_DROP for exact existing mechanism; no new empirical coverage'],
    covariance='State exact conditions/settling and check prime toys. A missing uniform bound is reported, not silently conditioned on an unseen phase; decisive independent channel/gap kills remain sufficient.',
    menu_rule='After all twelve proofs/toys and one committed-receipt signature check: retain only distinct laws with physical injectivity, universal no adjacent doubles, and no frozen theory kill; descending rank then catalogue order, at most3. If none, NO_ELIGIBLE_ARM and go directly to Outputs, as owner directs.',
    signature_rule='Read only committed coded_reader_cover EYE_GAPS after SIGNATURE_PROTOCOL freeze; authenticate bytes first; verify published gaps, opportunities and Omega and compare with necessary zero-gap signatures. One check, no new target statistic.',
    mask='Constructibility only: explicit49-token source-pair/key witnesses; report whether no-double channel itself is valid. No natural-source rate, solver, or Eye plaintext claim.',
    stage_caps_minutes=[40,60,40,40,60],delivery_reserve_minutes=25,
    verdict_order=['FAILED_CONTROL','NO_ELIGIBLE_ARM','KILLED','NULL_REACHES','UNPOWERED_COHORT','CANDIDATE','PARTIAL','MAP_TRADEOFF','NONE'],
    no_eligible_branch='Stages3/4/5 and their cohort-dependent controls are NOT_APPLICABLE, not incomplete; no event denominators or confidence intervals invented. Scoreboard delta empty; no Eye key bits removed.',
    repair_budget=dict(pre_group_no_value='log and fix',post_group_no_value=2,wrong_value_logic=1,formatting=3),
    off_menu=['WF','changed rail readers/actions atR63 strength','unchanged731 arms','unchanged710 pair arms','digit-coded input','delayed-rail repair','literalDICE24','Solitaire/seeded-RNG menus'])
save('PROTOCOL.json',protocol)
save('SIGNATURE_PROTOCOL.json',dict(allowed=['results/coded_reader_cover_20261030/EYE_GAPS.json'],committed_bytes_only=True,prediction='Any obligatory two-bank odd-gap-zero law disagrees with published positive odd counts. The C41 identity-key sublaw has the same necessary zero-odd signature for gaps3..11, but the whole cage law is not excluded.',checks=['eleven counts exactly match published list','opportunities from published nine lengths','O60,V72,Omega5/11'],no_raw_access=True))
lines=['|ID / persona|Predicted gaps FIRST|Mechanism and trade|Scoped novelty / nearest prior|','|---|---|---|---|']
for x in cat:lines.append('|'+ '|'.join([x['id']+' / '+x['persona'],x['predicted_gap_spectrum'],x['rule']+' Lateness: '+x['lateness_purchase']+' Map: '+x['passage_preservation'],str(x['scoped_new'])+' / '+', '.join(x['nearest_IDEAS_rows'])])+'|')
(D/'CATALOG.md').write_text('\n'.join(lines)+'\n')
seal('STAGE1_FREEZE.json')
clock('stage1_checkpoint')
