"""Final consumer C. Imports neither production constructor nor observer.
Radix expansion and received reverse incidences verify the complete report.
"""
from collections import Counter, defaultdict
from itertools import combinations

def consume(contract, rows, decision, meter):
    errors=Counter(); examples={}; checks=0
    def check(ok, category, detail=''):
        nonlocal checks
        checks+=1
        if not ok:
            errors[category]+=1
            examples.setdefault(category,str(detail)[:180])
    def good(x,r):
        meter.add('labels',len(x)+1); meter.add('transitions',len(x))
        return all(b != (r if j==0 else x[j-1]) for j,b in enumerate(x))
    def words(N,n):
        ans=[]
        for k in range(N**n):
            y=[0]*n; q=k
            for j in range(n-1,-1,-1): q,y[j]=divmod(q,N)
            meter.add('labels',n); ans.append(tuple(y))
        return ans
    def enc(a):
        meter.add('labels',3)
        return [82-((a+j)%83) if contract['naming'] else (a+j)%83 for j in (1,2,3)]
    bytype=defaultdict(list)
    for row in rows: bytype[row[0]].append(row)
    check(set(bytype)<=set(('center','edit','received','pair','certificate','native','boundary')),'record_types')
    physical_expected=0; centers_total=0; received_total=0; pair_total=0
    f_inc=k_inc=f_zero=k_zero=contrast=0; invalid_obs=0
    cert_summary=[]; domain_summary=[]
    for N,n in contract['domains']:
        reset=N-1 if contract['naming'] else 0
        ambient=words(N,n)
        xs=[x for x in ambient if good(x,reset)]
        lookup={x:i for i,x in enumerate(xs)}
        crows=[z for z in bytype['center'] if z[1:3]==[N,n]]
        rrows=[z for z in bytype['received'] if z[1:3]==[N,n]]
        prows=[z for z in bytype['pair'] if z[1:3]==[N,n]]
        erows=[z for z in bytype['edit'] if z[1:3]==[N,n]]
        check(len(crows)==len(xs),'center_coverage',(N,n))
        check({z[3] for z in crows}==set(range(len(xs))),'center_ids',(N,n))
        expected_inc={}; fballs=[set() for x in xs]; kballs=[set() for x in xs]
        # Independent incidence: a valid center can only be y itself or a
        # single-coordinate neighbor; membership in radix-built V is exact.
        for y in ambient:
            ids=set()
            if y in lookup: ids.add(lookup[y])
            for p in range(n):
                for b in range(N):
                    if b==y[p]: continue
                    z=y[:p]+(b,)+y[p+1:]; meter.add('labels',n+1)
                    meter.add('incidences')
                    if z in lookup: ids.add(lookup[z])
            ids=sorted(ids); kis=ids if y in lookup else []
            expected_inc[y]=(ids,kis)
            for i in ids: fballs[i].add(y)
            for i in kis: kballs[i].add(y)
        for z in crows:
            i=z[3]
            if i>=len(xs): check(False,'center_index',i); continue
            x=xs[i]; meter.add('labels',n)
            check(z[4]==list(x),'center_word',(N,n,i))
            t=sum((reset if p==0 else x[p-1])==x[p+1] for p in range(n-1))
            kv=1 if n==0 else 2+n*(N-3)+t
            check(z[5]==1+n*(N-1),'full_volume',(N,n,i))
            check(z[6]==kv==len(kballs[i]),'neighbor_volume',(N,n,i))
        check(len(rrows)==len(ambient),'ambient_coverage',(N,n))
        check({tuple(z[3]) for z in rrows}==set(ambient),'ambient_ids',(N,n))
        for z in rrows:
            y=tuple(z[3]); meter.add('labels',n)
            if y not in expected_inc: check(False,'ambient_word',y); continue
            fi,ki=expected_inc[y]
            check(z[4]==(y in lookup),'received_valid',y)
            check(z[5]==fi and z[6]==ki,'received_incidence',y)
        expected_edit_keys=set()
        for i,x in enumerate(xs):
            expected_edit_keys.add((i,-1,-1))
            for p in range(n):
                expected_edit_keys.update((i,p,b) for b in range(N) if b!=x[p])
        check(len(erows)==len(expected_edit_keys),'edit_coverage',(N,n))
        check({tuple(z[3:6]) for z in erows}==expected_edit_keys,'edit_ids',(N,n))
        for z in erows:
            i,p,b=z[3:6]
            if (i,p,b) not in expected_edit_keys: check(False,'edit_key',(i,p,b)); continue
            y=list(xs[i]); meter.add('labels',n+1)
            if p>=0: y[p]=b
            check(z[6]==y,'physical_edit',(N,n,i,p,b))
            actual=tuple(z[6])
            if actual not in expected_inc: check(False,'edit_alphabet',actual); continue
            fi,ki=expected_inc[actual]
            check(z[7]==(actual in lookup),'edit_valid',actual)
            check(z[8]==fi and z[9]==ki,'edit_candidates',actual)
            fs=list(xs[fi[0]]) if len(fi)==1 else []
            ks=list(xs[ki[0]]) if len(ki)==1 else []
            meter.add('labels',len(fs)+len(ks))
            check(z[10]==fs and z[11]==ks,'physical_corrected_state',actual)
            invalid_obs+=actual not in lookup
        # Reverse incidence, not Hamming/hybrid formulas, produces intersections.
        reverse=[defaultdict(list),defaultdict(list)]
        for y,(fi,ki) in expected_inc.items():
            for k,ids in enumerate((fi,ki)):
                for i,j in combinations(ids,2):
                    reverse[k][i,j].append(y); meter.add('incidences')
        pkeys=set(combinations(range(len(xs)),2))
        check(len(prows)==len(pkeys),'pair_coverage',(N,n))
        check({tuple(z[3:5]) for z in prows}==pkeys,'pair_ids',(N,n))
        adj=[[set() for x in xs] for k in range(2)]
        for i,j in pkeys:
            for k in range(2):
                if reverse[k][i,j]: adj[k][i].add(j); adj[k][j].add(i)
        for z in prows:
            i,j=z[3:5]; meter.add('pairs')
            if (i,j) not in pkeys: check(False,'pair_key',(i,j)); continue
            dist=sum(a!=b for a,b in zip(xs[i],xs[j])); meter.add('labels',2*n)
            shared=[sorted(reverse[k][i,j]) for k in range(2)]
            check(z[5]==dist,'pair_distance',(N,n,i,j))
            check(z[6:8]==[[list(y) for y in v] for v in shared],'pair_intersection',(N,n,i,j))
            check(len(shared[0])==({1:N,2:2}.get(dist,0)),'ambient_intersection_law',(N,n,i,j))
            if dist==2 and not shared[1]: contrast+=1
            f_zero+=not shared[0]; k_zero+=not shared[1]
        for ch in ('F','K'):
            zs=[z for z in bytype['certificate'] if z[1:4]==[N,n,ch]]
            check(len(zs)==1,'certificate_coverage',(N,n,ch))
            if len(zs)!=1: continue
            cert=zs[0][4]; k=ch=='K'; balls=(fballs,kballs)[k]
            volumes=[len(b) for b in balls]
            universe=len(xs) if k else len(set().union(*balls)) if balls else 0
            used=0; pack=0
            for v in sorted(volumes):
                if used+v>universe: break
                used+=v; pack+=1
            check(cert['volumes']==volumes and cert['packing']==pack,'packing_certificate',(N,n,ch))
            lower=cert['lower']; groups=cert['cliques']
            check(len(set(lower))==len(lower) and all(0<=i<len(xs) for i in lower),'lower_indices',(N,n,ch))
            for i,j in combinations(lower,2):
                meter.add('graph'); check(j not in adj[k][i],'lower_conflict',(N,n,ch,i,j))
            flat=[i for group in groups for i in group]
            check(sorted(flat)==list(range(len(xs))),'clique_partition',(N,n,ch))
            for group in groups:
                for i,j in combinations(group,2):
                    meter.add('graph'); check(j in adj[k][i],'clique_nonedge',(N,n,ch,i,j))
            check(cert['upper']==min(pack,len(groups)) and len(lower)<=cert['upper'],'upper_certificate',(N,n,ch))
            cert_summary.append([N,n,ch,len(lower),cert['upper'],pack,len(groups)])
        physical_expected+=len(expected_edit_keys); centers_total+=len(xs)
        received_total+=len(ambient); pair_total+=len(pkeys)
        f_inc+=sum(map(len,fballs)); k_inc+=sum(map(len,kballs))
        domain_summary.append([N,n,len(xs),len(expected_edit_keys),sum(map(len,kballs)),len(pkeys)])
    native_count=0; native_invalid=0; native_correct=0; native_summary=[]
    for A in contract['native']:
        nr=[z for z in bytype['native'] if z[1]==A]
        keys=set()
        for a in range(A):
            keys.add((a,-1,-1)); x=enc(a)
            for p in range(3): keys.update((a,p,b) for b in range(83) if b!=x[p])
        check(len(nr)==A*247,'native_coverage',A)
        check({tuple(z[2:5]) for z in nr}==keys,'native_keys',A)
        inv=correct=0
        for z in nr:
            a,p,b=z[2:5]
            if (a,p,b) not in keys: check(False,'native_key',z[2:5]); continue
            expected=enc(a)
            if p>=0: expected[p]=b
            check(z[5]==expected,'native_physical_edit',(A,a,p,b))
            y=z[5]
            residues=sorted(((82-v if contract['naming'] else v)-i)%83 for i,v in enumerate(y,1))
            meter.add('labels',9)
            inferred=residues[1]
            check(z[6]==inferred==a,'physical_decoded_source',(A,a,p,b))
            target=enc(z[6])
            check(z[7]==target,'physical_reencryption',(A,a,p,b))
            check(z[8]==(z[5]!=target),'physical_corrected_flag',(A,a,p,b))
            valid_received=good(y,82 if contract['naming'] else 0)
            check(z[9]==valid_received,'native_received_valid',(A,a,p,b))
            inv+=not valid_received; correct+=z[6]==a
        native_count+=len(nr); native_invalid+=inv; native_correct+=correct
        boundaries=[]
        for a in range(A):
            for b in range(A):
                meter.add('pairs'); meter.add('labels',2)
                if (a+3)%83==(b+1)%83: boundaries.append([a,b])
        br=[z for z in bytype['boundary'] if z[1]==A]
        check(len(br)==1 and br[0][2:]==[boundaries,A*A],'concatenation_counterexample',A)
        check(len(boundaries)==A-2,'boundary_count',A)
        native_summary.append([A,len(nr),inv,correct,len(boundaries)])
    physical_expected+=sum(A*247 for A in contract['native'])
    check(decision['physical']==physical_expected,'physical_count')
    check(decision['native_correct']==native_correct,'decision_native')
    check(decision['status']==('INCOMPLETE' if contract['capped'] else 'COMPLETE'),'cap_as_exact')
    check(decision['verdict']=='SYNTHETIC_CHANNEL_GEOMETRY','verdict_integrity')
    check(not decision['K_requires_distance3'],'distance2_law')
    check(not contract['upper_is_achievable'],'bound_as_achievability')
    check(decision['framing_charged'] and contract['framed_native'] and contract['labels_per_source']==3,'framing_cost')
    check(not decision['universal_concatenation'] and contract['standalone_only'],'standalone_contract')
    check(not decision['statistical_claim'],'no_statistical_claim')
    meter.add('parser',checks+len(rows))
    invariant=dict(centers=centers_total,observations=physical_expected,
        ambient=received_total,pairs=pair_total,F_incidences=f_inc,K_incidences=k_inc,
        F_zero_pairs=f_zero,K_zero_pairs=k_zero,distance2_K_separated=contrast,
        invalid_tiny_observations=invalid_obs,native=native_summary,domains=domain_summary)
    return dict(accepted=not errors,checks=checks,errors=dict(errors),examples=examples,
                invariants=invariant,certificate_bounds=cert_summary)
