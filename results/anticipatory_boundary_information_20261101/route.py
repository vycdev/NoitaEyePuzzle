"""Shared schema, exact cover DP and report producer; independence limits disclosed."""
import json,itertools,math,heapq,hashlib
from engines import words,permutations,problem,source_row,native

def encoded(obj): return (json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n').encode()
def digest(data): return hashlib.sha256(data).hexdigest()

def conflicts(f,g):
    f=dict(f); g=dict(g)
    return any((q in g and g[q]!=z) or any(t!=q and v==z for t,v in g.items()) for q,z in f.items())

def partitions(n,k):
    if k<=0: return
    def rec(seq,top):
        if len(seq)==n: yield seq; return
        for c in range(min(top+1,k-1)+1): yield from rec(seq+[c],max(top,c))
    yield from rec([0],0)

def certificate(rows,k):
    out=[]; bad={(i,j):conflicts(rows[i]['constraints'],rows[j]['constraints']) for i in range(len(rows)) for j in range(i)}
    for part in partitions(len(rows),k-1):
        pair=next(([i,j] for i in range(len(rows)) for j in range(i) if part[i]==part[j] and bad[i,j]),None)
        out.append([part,pair])
    return out

def optimum(masks,n):
    full=(1<<n)-1; dp=[n+1]*(full+1); paths=[None]*(full+1); dp[0]=0; paths[0]=[]
    for s in range(full+1):
        if paths[s] is None: continue
        for j,t in enumerate(masks):
            z=s|t
            if dp[s]+1<dp[z]: dp[z]=dp[s]+1; paths[z]=paths[s]+[j]
    return dp[full],paths[full]

def entropy_cost(assignment,k):
    count=[assignment.count(j) for j in range(k)]; n=sum(count)
    h=-sum(c/n*math.log2(c/n) for c in count if c)
    heap=[c for c in count if c]; heapq.heapify(heap); weighted=0
    while len(heap)>1:
        t=heapq.heappop(heap)+heapq.heappop(heap); weighted+=t; heapq.heappush(heap,t)
    return dict(prior='uniform over binary words at this fixed length',index_counts=count,
                index_entropy_bits=h,huffman_expected_bits_numerator=weighted,
                huffman_expected_bits_denominator=n,expected_cost_optimal_over_all_covers=False)

def summarize(rows,decks,length):
    masks=[sum((1<<i) for i,r in enumerate(rows) if j in r['compatible']) for j in range(len(decks))]
    k,cover=optimum(masks,len(rows))
    if cover is None:
        support=sorted({tuple(r['canonical']) for r in rows})
        return dict(length=length,source_count=len(rows),trial_count=len(rows)*len(decks),
                    canonical_support=[list(d) for d in support],canonical_count=len(support),
                    deck_masks=masks,optimum_states=None,worst_case_bits=None,cover_indices=[],
                    assignment=[-1]*len(rows),lower_certificate=[],expected=dict(no_compatible_cover=True))
    assignment=[next(i for i,j in enumerate(cover) if j in r['compatible']) for r in rows]
    support=sorted({tuple(r['canonical']) for r in rows})
    return dict(length=length,source_count=len(rows),trial_count=len(rows)*len(decks),
                canonical_support=[list(d) for d in support],canonical_count=len(support),
                deck_masks=masks,optimum_states=k,worst_case_bits=(k-1).bit_length(),
                cover_indices=cover,assignment=assignment,lower_certificate=certificate(rows,k),
                expected=entropy_cost(assignment,k))

def observe(obj):
    physical_bad=sum(r['selected_wire']!=r['target'] for g in obj['groups'] for r in g['rows'])
    return dict(selected_wire_mismatches=physical_bad,
                incompatible_trials=sum(len(obj['decks'])-len(r['compatible']) for g in obj['groups'] for r in g['rows']),
                trial_rows=sum(len(r['trial_wires']) for g in obj['groups'] for r in g['rows']),
                empty_sources=sum(not r['source'] for g in obj['groups'] for r in g['rows']),
                zero_bit_lengths=[s['length'] for s in obj['summaries'] if s['worst_case_bits']==0])

def decide(obj,obs):
    return dict(verdict='FINITE_INTERFACE_COMPLETE' if obs['selected_wire_mismatches']==0 else 'PHYSICAL_CONTRACT_REJECTED',
                exact=not obj['capped'],optima=[s['optimum_states'] for s in obj['summaries']],
                native_lower_states=[x['lower_states'] for x in obj['native']],
                owner_gate_used=False,eye_read=False,observer=obs)

def render(obj,decision):
    return ('# Anticipatory advice catalogue\n\nInterface: immediate PRE output; source-dependent initial deck; lengths separate.\n'
            +'Optimum states: '+','.join(map(str,decision['optima']))+'\n'
            +'Verdict: '+decision['verdict']+'\n\n<!-- OBJECT -->\n```json\n'+encoded(obj).decode()
            +'```\n<!-- DECISION -->\n```json\n'+encoded(decision).decode()+'```\n<!-- END -->\n').encode()

def construct(engine='A',fault='none',companion='none'):
    p=problem(5,2,companion=='conjugacy'); decks=permutations(5); groups=[]
    for length in range(4):
        rows=[source_row(w,p,decks,engine,fault,companion) for w in words(length)]
        groups.append(dict(length=length,rows=rows))
    summaries=[summarize(g['rows'],decks,g['length']) for g in groups]
    obj=dict(schema=1,problem=p,decks=decks,groups=groups,summaries=summaries,
             native=native(engine,fault,companion=='conjugacy'),
             claims=dict(bound_type='compatibility_cover',charged_advice=True,framing='fixed_length',
                         lower_states=[s['optimum_states'] for s in summaries],
                         canonical_is_upper_only=True,interface='immediate_PRE_deck_only'),capped=False)
    if fault=='canonical_lower':
        obj['claims']['bound_type']='canonical_support_lower'; obj['claims']['canonical_is_upper_only']=False
        obj['claims']['lower_states']=[s['canonical_count'] for s in summaries]
    elif fault=='pooled_lengths': obj['claims']['framing']='pooled_lengths'
    elif fault=='free_advice': obj['claims']['charged_advice']=False
    elif fault=='missing_empty': groups[0]['rows']=[]
    elif fault=='missing_zero': obj['summaries']=summaries[1:]
    elif fault=='false_optimum': summaries[-1]['optimum_states']+=1
    elif fault=='false_bound': obj['claims']['lower_states'][-1]+=1
    elif fault=='cap': obj['capped']=True
    obs=observe(obj); decision=decide(obj,obs)
    if fault=='verdict': decision['verdict']='PROOF_PARTIAL'
    if fault=='cap': decision['exact']=True
    report=render(obj,decision)
    if fault=='report': report=report.replace(b'Optimum states: ',b'Optimum states: 999,',1)
    return obj,decision,report
