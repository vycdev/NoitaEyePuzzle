"""Counting and existential equality-screen controls, synthetic only."""
from kc1152_solver import *
def api():
    ns=dict(math=math,random=random,collections=collections)
    defs('scripts/m96_1141_countgate.py',['summary','expectation','admission_report'],ns)
    return ns
def signature_for_key(acts,q,n,a):
    qi=[q.index(p) for p in range(n)]
    return tuple(qi[r] for r in banks(n,a)),tuple(qi[P[q[y]]] for y in range(n) for P in acts)
def controls():
    clock('stage2_controls_before');rows=[]
    for i in range(6):
        n,a=7,3;model='A4';rule='FREE' if i%2==0 else 'BLOCK3';words=[[x,k] for x in range(2) for k in range(3)]
        rr=random.Random(1152010000+i);q=list(range(n))
        for c in sorted({color(rule,p,n) for p in range(n)}):
            group=[p for p in range(n) if color(rule,p,n)==c];shuffled=group[:];rr.shuffle(shuffled)
            for y,p in zip(group,shuffled):q[y]=p
        pt=[[rr.randrange(a) for _ in range(7)],[rr.randrange(a) for _ in range(5)]]
        ct=encode(pt,actions(model,tuple(words[i%6]),n,a),q,n,a)
        expected=set()
        for w in words:
            acts=actions(model,tuple(w),n,a)
            for z in itertools.permutations(range(n)):
                if any(color(rule,y,n)!=color(rule,p,n) for y,p in enumerate(z)):continue
                if decode(ct,acts,z,n,a) is not None:expected.add((tuple(w),z))
        got=solve(ct,words,model,rule,n,a,cap=30,enumerate_all=True)
        actual={(tuple(k['word']),tuple(k['q'])) for k in got['keys']}
        assert got['status']!='UNKNOWN' and actual==expected,(i,len(actual),len(expected))
        # Independent equivalence census: direct glyph-coordinate signatures.
        orbit={canonical(actions(model,tuple(w),n,a),rule,n,a) for w in words}
        direct={signature_for_key(actions(model,tuple(w),n,a),z,n,a) for w in words for z in itertools.permutations(range(n)) if all(color(rule,y,n)==color(rule,p,n) for y,p in enumerate(z))}
        assert len(direct)==len(orbit)*name_count(rule,n)
        # For a fixed key exactly a^k ciphertexts out of n^k survive.
        w=words[0];acts=actions(model,tuple(w),n,a)
        language={tuple(encode([p],acts,q,n,a)[0]) for p in itertools.product(range(a),repeat=3)}
        assert len(language)==a**3
        rows.append(dict(seed=1152010000+i,naming=rule,keys=len(actual),direct_map_classes=len(direct),canonical_classes=len(orbit),constant_reach=a,length3_ciphertexts=len(language)))
    # Proven faults: shared reset's first output cannot differ for equal supplied
    # first letters; no next output can equal the previous output in A4.
    faults=[]
    for ct,crib,premise in [([[0],[1]],[[0],[0]],'Two reset bodies start with source0 but have different first glyphs.'),([[0,0]],[[]],'For every A4 action, pull_a(reader_b) differs from reader_a for all a,b.')]:
        w=[[x,k] for x in range(2) for k in range(3)]
        if len(ct)==1:
            for word in w:
                acts=actions('A4',tuple(word),7,3);rs=banks(7,3)
                assert all(acts[x][r]!=rs[x] for x in range(3) for r in rs)
        prod=solve(ct,w,n=7,a=3,rule='FREE',crib=crib,cap=10)
        mut=solve(ct,w,n=7,a=3,rule='FREE',crib=crib,cap=10,mutant=True)
        assert prod['status']=='UNSAT'
        faults.append(dict(premise=premise,production=prod['status'],mechanism_disabled_mutant=mut['status']))
    assert any(f['mechanism_disabled_mutant']=='SAT' for f in faults)
    receipt=dict(status='PASS',reduced=rows,faults=faults,countgate=pin(ROOT/'scripts/m96_1141_countgate.py'),countgate_invocation='Unchanged AST definitions; task-owned namespace avoids historical IO and clock side effects.')
    write(R/'CONTROLS1152.json',receipt);clock('stage2_controls_checkpoint',packets=6,faults=2)
def screen(acts,n=83,a=27):
    rs=banks(n,a)
    # Exact copy-map witness: two one-letter contexts induce these whole-deck
    # relabellings of an identical following source block. Initial glyph naming
    # conjugates both maps and preserves their commutator.
    pair=next(((x,y,p) for x in range(a) for y in range(x) for p in range(n) if acts[x][acts[y][p]]!=acts[y][acts[x][p]]),None)
    # Give both bodies common source prefix00, then distinct fork letters x,y.
    # At clocks3/4, the common prefix permutation cancels. These short paths
    # can witness F even though no legal within-body adjacent outputs agree.
    sites=collections.defaultdict(list)
    for x in range(a):
        for u in range(a):sites[acts[x][rs[u]]].append((x,u))
    F=None
    for y in range(a):
        for z in range(a):
            for v in range(a):
                site=acts[y][acts[z][rs[v]]]
                match=next(((x,u) for x,u in sites[site] if x!=y),None)
                if match is not None:
                    x,u=match;F=dict(bodyA_context=[0,0,x],bodyA_source=u,bodyB_context=[0,0,y,z],bodyB_source=v,clocks=[3,4],cancelled_common_prefix_site=site)
                    break
            if F is not None:break
        if F is not None:break
    return dict(noncommuting_copy_relabellings=pair is not None,commutator_witness=pair,UNARY_SCREEN1100_F=F is not None,F_witness=F,scope='Existential mechanism capability, not full observed-mask/source-distribution replication.')
def counts():
    clock('stage2_count_before');decl=read(R/'DECLARATIONS1152.json');ap=api();reports=[]
    only=next((x.split('=',1)[1] for x in sys.argv if x.startswith('--only=')),None)
    for route in decl['routes']:
        if only and route['id']!=only:continue
        signatures=set();screens=[]
        for w in route['words']:
            act=actions(route['model'],tuple(w));signatures.add(canonical(act,route['naming']))
            if not screens or not (screens[-1]['noncommuting_copy_relabellings'] and screens[-1]['UNARY_SCREEN1100_F']):screens.append(screen(act))
        M=len(route['words']);Q=name_count(route['naming']);classes=len(signatures)*Q
        diagnostics=[]
        def horizon(raw):
            d,status=first_death(raw,route,cap=.01);diagnostics.append(dict(first_death=d,status=status));return d
        report=ap['admission_report'](label=route['id'],mechanical_count=M,naming_count=Q,alias_classes=classes,reach=[27],first_death=horizon,samples=64,seed_base=1152200000,horizon=1027,proof=dict(paid='All declared mechanical words times product of factorials of the declared naming-color strata.',aliases='Rooted edge-labelled pull graph reaches all83sites. Rooted traversal is unique; canonical reader indices, edge tables and site colors classify mechanical words up to exactly the naming subgroup. Every class has |G| distinct glyph-coordinate representations because an automorphism fixing reader0 fixes its full orbit.',reach='At every legal prefix, 27 distinct readers in a permutation deck emit27 distinct glyphs. A fixed key accepts iid glyphs with conditional probability27/83, regardless of dependence between different keys.',warning='The E1027 formula is iid cell input, not the opening-conditioned or natural-source posterior. Counting identifies sparse random support; it proves neither plaintext uniqueness nor practical recovery.'))
        report.update(classification='DIES_ON_ANY_TEXT' if report['expected_random_survivors49']['log10']<0 else 'IDENTIFIABLE' if report['admitted'] else 'PAD_LIKE',mechanical_isomorphism_classes=len(signatures),screens=screens,passes_both_screens=any(s['noncommuting_copy_relabellings'] and s['UNARY_SCREEN1100_F'] for s in screens),horizon_diagnostics=diagnostics,horizon_qualification='first49 ascending exact-prefix calls, .01s/query. None in generic COUNTGATE horizon arrays is censored, not a proved1027survival. See explicit statuses; mandatory full1027diagnostic is incomplete under resume time limit.',counting_admission_only=True)
        # The reusable API assumes None means survival to its horizon. This
        # adapter has explicit UNKNOWNs, so never expose that number as a rate.
        report['generic_api_uniform_survive49_unusable']=report.pop('uniform_survive49')
        report['diagnostic_observation_limit']=49
        un=diagnostics[:64]
        report['survive49_diagnostic']=dict(exact_survivors=sum(x['status']=='SURVIVED49' for x in un),exact_deaths=sum(x['status']=='EXACT' for x in un),unknown=sum(x['status']=='UNKNOWN' for x in un),denominator=64)
        reports.append(report)
        print(route['id'],report['classification'],report['mechanical_bits']+report['naming_bits'],report['expected_random_survivors49']['log10'],report['expected_random_alias_classes1027']['log10'],report['passes_both_screens'],flush=True)
    if only:
        prior=read(R/'COUNT1152.json');reports=prior['reports']+reports
    write(R/'COUNT1152.json',dict(reports=reports,exact_window_bits=[49*math.log2(83/27),1027*math.log2(83/27)-math.log2(1e6)],upper_bound_note='Other inventoried families are NOT_COUNTED, rather than assigned invented nominal seed entropy or unproved alias counts.'))
    clock('stage2_count_checkpoint',routes=len(reports))
if __name__=='__main__':
    if '--controls' in sys.argv:controls()
    else:counts()
