"""Report-first independent final checker. Dictionary physical reference, no optimizer."""
import json,itertools,math,heapq

def check(report,object_bytes,decision_bytes):
    errors={}; first={}; visited=0; source_visits=0; label_checks=0; pair_tests=0
    def err(key,detail=True):
        errors[key]=errors.get(key,0)+1
        if key not in first: first[key]=detail
    # Parse complete actual report before reading companion objects or an oracle.
    text=report.decode(); left='<!-- OBJECT -->\n```json\n'; middle='```\n<!-- DECISION -->\n```json\n'; end='```\n<!-- END -->\n'
    header,body=text.split(left); object_text,body=body.split(middle); decision_text,tail=body.split(end)
    o=json.loads(object_text); d=json.loads(decision_text)
    if tail: err('trailing_report')
    if o!=json.loads(object_bytes) or d!=json.loads(decision_bytes): err('report_stream_disagreement')
    expected_header=('# Anticipatory advice catalogue\n\nInterface: immediate PRE output; source-dependent initial deck; lengths separate.\n'
                     +'Optimum states: '+','.join(str(x) for x in d['optima'])+'\nVerdict: '+d['verdict']+'\n\n')
    if header!=expected_header: err('visible_report')
    decks=[list(x) for x in itertools.permutations(range(5))]
    if o['decks']!=decks: err('deck_domain')
    p=o['problem']; names=p['readers']; conjugacy=names==[4,3]
    # Reconstruct whole rule independently in dictionary coordinates.
    def rule(n,a,conj):
        slot=lambda j:n-1-j if conj else j
        naming=lambda j:n-1-j if conj else j
        d0={slot(j):naming(j) for j in range(n)}; action={}
        for x in range(a):
            action[x]={}
            for j in range(n):
                t=j
                if x and j==x: t=(x+1)%a
                elif x and j==(x+1)%a: t=x
                action[x][slot(j)]=slot((t+n//2)%n)
        return d0,action,[slot(j) for j in range(a)]
    d0,act,read=rule(5,2,conjugacy)
    if p!=dict(N=5,A=2,readers=read,D0=[d0[j] for j in range(5)],U=[[act[x][j] for j in range(5)] for x in range(2)]): err('global_rule')
    def b(w,n,a,conj):
        nonlocal label_checks
        deck,ac,rd=rule(n,a,conj); y=[]
        for x in w:
            y.append(deck[rd[x]]); deck={j:deck[ac[x][j]] for j in range(n)}; label_checks+=n+1
        return y
    def e(w,n=5,a=2,conj=conjugacy): return b(w[::-1],n,a,conj)[::-1]
    def pre(w,g,ac=act,rd=read):
        nonlocal label_checks
        deck=dict(enumerate(g)); y=[]
        for x in w:
            # Move each old label to its image under U: this is PRE inverse update.
            deck={ac[x][q]:z for q,z in deck.items()}; y.append(deck[rd[x]])
            label_checks+=len(g)+1
        return y
    def canonical(w,n=5,a=2,conj=conjugacy):
        nonlocal label_checks
        deck,ac,rd=rule(n,a,conj)
        for x in reversed(w): deck={q:deck[ac[x][q]] for q in range(n)}; label_checks+=n
        return [deck[j] for j in range(n)]
    def inverse(y,n=5,a=2,conj=conjugacy):
        nonlocal label_checks
        deck,ac,rd=rule(n,a,conj); recovered=[]
        for z in reversed(y):
            q=next(j for j in range(n) if deck[j]==z)
            if q not in rd: return None
            x=rd.index(q); recovered.append(x)
            deck={j:deck[ac[x][j]] for j in range(n)}; label_checks+=n+1
        return recovered[::-1]
    def merge(constraints):
        out={}; back={}
        for q,z in constraints:
            if q in out and out[q]!=z or z in back and back[z]!=q: return None
            out[q]=z; back[z]=q
        return sorted([q,z] for q,z in out.items())
    def completion_count(f):
        # Independent recursively assigned unused labels; not the factorial implementation.
        def recurse(q,used):
            if q==5: return 1
            if q in fixed:
                if fixed[q] in used: return 0
                return recurse(q+1,used|{fixed[q]})
            return sum(recurse(q+1,used|{z}) for z in range(5) if z not in used)
        if f is None: return 0
        fixed=dict(f); return recurse(0,set())
    groups=o['groups']; summaries=o['summaries']
    if [g['length'] for g in groups]!=list(range(4)): err('length_domain')
    if [s['length'] for s in summaries]!=list(range(4)): err('zero_or_length_summary')
    selected_bad=0; total_incompatible=0; empty=0; corrected_optima=[]
    for group in groups:
        length=group['length']; rows=group['rows']
        expected_sources=[list(x) for x in itertools.product((0,1),repeat=length)]
        if [r['source'] for r in rows]!=expected_sources: err('source_domain',length)
        true_compat=[]; true_constraints=[]; support=[]
        for r in rows:
            source_visits+=1; w=r['source']; target=e(w); empty+=not w
            if r['target']!=target: err('target',w)
            if any(x==y for x,y in zip(target,target[1:])): err('no_doubles',w)
            recovered=inverse(target)
            if recovered!=w or e(recovered)!=target: err('inverse_reencrypt',w)
            can=canonical(w); support.append(can)
            if r['canonical']!=can: err('canonical',w)
            slots=pre(w,list(range(5))); f=merge(zip(slots,target)); true_constraints.append(f)
            if r['slots']!=slots or r['constraints']!=f: err('slot_constraints',w)
            trials=[]; compatible=[]
            for j,deck in enumerate(decks):
                wire=pre(w,deck); trials.append(wire); visited+=1
                if wire==target: compatible.append(j)
            true_compat.append(compatible); total_incompatible+=120-len(compatible)
            if r['trial_wires']!=trials: err('physical_trial_wires',w)
            if r['compatible']!=compatible: err('compatible_deck_set',w)
            count=completion_count(f)
            if r['completion_count']!=count or count!=len(compatible): err('partial_completion',w)
            selected=r['selected_deck']; legal=sorted(selected)==list(range(5))
            actual=pre(w,selected) if legal else None
            if not legal or r['selected_wire']!=actual: err('selected_physical_trace',w)
            if actual!=target: err('selected_boundary_consistency',w)
            selected_bad+=r['selected_wire']!=r['target']
        match=[s for s in summaries if s['length']==length]
        if not match: continue
        s=match[0]; m=len(rows)
        if s['source_count']!=len(expected_sources) or s['trial_count']!=120*len(expected_sources): err('summary_domain',length)
        unique=sorted({tuple(d) for d in support})
        if s['canonical_support']!=[list(d) for d in unique] or s['canonical_count']!=len(unique): err('canonical_support',length)
        masks=[sum(1<<i for i,cs in enumerate(true_compat) if j in cs) for j in range(120)]
        if s['deck_masks']!=masks: err('deck_masks',length)
        cover=s['cover_indices']; k=s['optimum_states']; corrected_optima.append(k)
        if k is None:
            # Faulty physical laws can have no compatible deck. Finish all source
            # semantics above, then reject this law without treating it as exact E.
            if s['worst_case_bits'] is not None or cover or s['assignment']!=[-1]*m or s['lower_certificate'] or s['expected']!=dict(no_compatible_cover=True): err('malformed_infeasible_cover',length)
            err('infeasible_physical_cover',length)
            continue
        if k!=len(cover) or k<1: err('false_optimum',length)
        union=0
        for j in cover:
            if 0<=j<120: union|=masks[j]
            else: err('illegal_cover_index',j)
        if union!=(1<<len(expected_sources))-1: err('cover_not_covering',length)
        if s['worst_case_bits']!=(k-1).bit_length(): err('advice_bits',length)
        assignment=[]
        for i in range(m):
            options=[c for c,j in enumerate(cover) if j in true_compat[i]]
            assignment.append(options[0] if options else -1)
        if s['assignment']!=assignment: err('cover_assignment',length)
        # A direct universal partition certificate check, NOT an optimizing solver.
        cert=s['lower_certificate']; index=0
        def exhaustive(seq,maximum,limit):
            if len(seq)==m:
                yield seq; return
            for color in range(min(maximum+1,limit-1)+1):
                yield from exhaustive(seq+[color],max(maximum,color),limit)
        if k>1 and m:
            for part in exhaustive([0],0,k-1):
                entry=cert[index] if index<len(cert) else None; index+=1
                if not entry or entry[0]!=part or not entry[1]: err('lower_certificate_missing_conflict',length); continue
                i,j=entry[1]
                pair_tests+=1
                if not (0<=j<i<m and part[i]==part[j]) or merge(true_constraints[i]+true_constraints[j]) is not None: err('lower_certificate_false_pair',length)
        if index!=len(cert): err('lower_certificate_domain',length)
        ex=s['expected']; counts=[assignment.count(j) for j in range(len(cover))]; total=len(expected_sources)
        h=-sum(c/total*math.log2(c/total) for c in counts if c)
        hp=[c for c in counts if c]; heapq.heapify(hp); weighted=0
        while len(hp)>1:
            v=heapq.heappop(hp)+heapq.heappop(hp); weighted+=v; heapq.heappush(hp,v)
        if ex!=dict(prior='uniform over binary words at this fixed length',index_counts=counts,index_entropy_bits=h,huffman_expected_bits_numerator=weighted,huffman_expected_bits_denominator=total,expected_cost_optimal_over_all_covers=False): err('expected_cost',length)
    wanted_claims=dict(bound_type='compatibility_cover',charged_advice=True,framing='fixed_length',lower_states=corrected_optima,canonical_is_upper_only=True,interface='immediate_PRE_deck_only')
    if o['claims']!=wanted_claims: err('interface_bound_claim')
    native=o['native']; required=[(7,2,[[0,0],[0,1]]),(83,27,[[2,0],[2,1],[2,2]]),(83,30,[[2,0],[2,1],[2,2]])]
    if len(native)!=3: err('native_domain')
    for record,(n,a,family) in zip(native,required):
        wires=[e(w,n,a,conjugacy) for w in family]; lower=len({y[0] for y in wires}); source_visits+=len(family)
        for w,y in zip(family,wires):
            if inverse(y,n,a,conjugacy)!=w: err('native_inverse')
        wanted=dict(N=n,A=a,sources=family,wires=wires,lower_states=lower,lower_bits=(lower-1).bit_length(),upper_states=math.factorial(n),upper_bits=(math.factorial(n)-1).bit_length())
        if record!=wanted: err('native_bound_or_witness')
    expected_observer=dict(selected_wire_mismatches=selected_bad,incompatible_trials=total_incompatible,trial_rows=visited,empty_sources=empty,zero_bit_lengths=[s['length'] for s in summaries if s['worst_case_bits']==0])
    expected_decision=dict(verdict='FINITE_INTERFACE_COMPLETE' if selected_bad==0 else 'PHYSICAL_CONTRACT_REJECTED',exact=not o['capped'],optima=corrected_optima,native_lower_states=[r['lower_states'] for r in native],owner_gate_used=False,eye_read=False,observer=expected_observer)
    if d!=expected_decision: err('false_decision')
    if o['capped']: err('cap_not_exact')
    return dict(accepted=not errors,semantic_completed=True,report_parsed_first=True,visited_trial_rows=visited,
                visited_sources=source_visits,consumer_label_operations=label_checks,certificate_pair_tests=pair_tests,
                errors=errors,first_witness=first)
