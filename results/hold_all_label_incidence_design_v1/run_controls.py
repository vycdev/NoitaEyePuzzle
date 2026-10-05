import itertools, json, random, time
from pathlib import Path
HERE=Path(__file__).resolve().parent
M=83


def residues(T,L): return {t%L for t in T}

def cycle_floor(time_sets,L):
    counts=[0]*L
    for T in time_sets:
        for r in residues(T,L):counts[r]+=1
    return max(counts,default=0)

def cycle_exact(time_sets):
    L=len(time_sets);best=L+1
    for addresses in itertools.permutations(range(L)):
        used=set()
        for T,a in zip(time_sets,addresses):
            used.update((t-a)%L for t in T)
        best=min(best,len(used))
    return best

def partitions_floor(time_sets,exact=False):
    n=len(time_sets);full=(1<<n)-1;cost={}
    for mask in range(1,full+1):
        inds=[i for i in range(n) if mask>>i&1]
        subset=[time_sets[i] for i in inds]
        cost[mask]=cycle_exact(subset) if exact else cycle_floor(subset,len(subset))
    dp=[0]+[n+1]*(full)
    for mask in range(1,full+1):
        bit=mask&-mask;sub=mask
        best=n+1
        while sub:
            if sub&bit:best=min(best,cost[sub]+dp[mask^sub])
            sub=(sub-1)&mask
        dp[mask]=best
    return dp[full]

def tiny_oracles():
    rng=random.Random(2026100543);rows=[]
    for case in range(30):
        n=rng.randint(2,5)
        sets=[]
        for _ in range(n):
            vals={t for t in range(6) if rng.random()<0.38}
            if not vals:vals={rng.randrange(6)}
            sets.append(vals)
        all_cycle=True
        for mask in range(1,1<<n):
            subset=[sets[i] for i in range(n) if mask>>i&1]
            if cycle_floor(subset,len(subset))>cycle_exact(subset):all_cycle=False
        relaxed=partitions_floor(sets,False);oracle=partitions_floor(sets,True)
        rows.append({'case':case,'label_count':n,'floor_partition_bound':relaxed,'exact_partition_support':oracle,'cycle_bounds_sound':all_cycle and relaxed<=oracle})
    return {'seed':2026100543,'cases':rows,'all_cycle_floors_sound':all(x['cycle_bounds_sound'] for x in rows),'all_partition_bounds_sound':all(x['floor_partition_bound']<=x['exact_partition_support'] for x in rows)}

def encrypt(plain,base,hold,initial):
    deck=list(initial);cipher=[]
    for selected in plain:
        cipher.append(deck[selected]);deck[selected],deck[hold]=deck[hold],deck[selected]
        moved=[None]*len(deck)
        for old,card in enumerate(deck):moved[base[old]]=card
        deck=moved
    return cipher

def decrypt_frame(cipher,hold,size):
    deck=list(range(size));labels=[]
    for card in cipher:
        coordinate=deck.index(card);labels.append(coordinate)
        deck[coordinate],deck[hold]=deck[hold],deck[coordinate]
    return labels

def gauge(base,initial):
    out=[None]*len(base)
    for old,image in enumerate(base):out[initial[old]]=initial[image]
    return out

def cycle_data(base,hold):
    unseen=set(range(len(base)))-{hold};cycles=[];addr={}
    while unseen:
        start=min(unseen);cur=start;cy=[]
        while cur not in cy:
            cy.append(cur);unseen.remove(cur);cur=base[cur]
        if cur!=start:raise AssertionError('not a permutation')
        for i,x in enumerate(cy):addr[x]=i
        cycles.append(cy)
    return cycles,addr

def physical_plant():
    seed=2026100559;rng=random.Random(seed);size=83;hold0=0
    lens=[2,3,5,7,11,13,17,24];order=list(range(1,size));rng.shuffle(order)
    base=list(range(size));cycles=[];cur=0
    for L in lens:
        cy=order[cur:cur+L];cur+=L;cycles.append(cy)
        for u,v in zip(cy,cy[1:]+cy[:1]):base[u]=v
    initial=list(range(size));rng.shuffle(initial)
    codes=[cy[0] for cy in cycles];codes.extend(rng.sample([x for x in order if x not in codes],27-len(codes)))
    lengths=[115,115]+[114]*6;ciphertexts=[];plains=[]
    for L in lengths:
        plain=[rng.choice(codes) for _ in range(L)];plains.append(plain);ciphertexts.append(encrypt(plain,base,hold0,initial))
    gb=gauge(base,initial);gh=initial[hold0];gc,addr=cycle_data(gb,gh)
    times={x:set() for x in range(size) if x!=gh};checks=0
    for cipher,plain in zip(ciphertexts,plains):
        frame=decrypt_frame(cipher,gh,size)
        for t,label in enumerate(frame):
            if label==gh:raise AssertionError('hold event')
            times[label].add(t)
            decoded=initial[plain[t]]
            L=next(len(cy) for cy in gc if decoded in cy)
            if addr[decoded]!=(addr[label]+t)%L:raise AssertionError('cycle recurrence')
            checks+=1
    if set(times)!=set(range(size))-{gh}:raise AssertionError('not all labels observed')
    L=82;incidence=[0]*L
    for T in times.values():
        for r in residues(T,L):incidence[r]+=1
    cap=max(incidence)
    body_ceiling=sum((n+L-1)//L for n in lengths)
    return {'seed':seed,'cycle_lengths':sorted(lens),'body_lengths':lengths,'event_count':sum(lengths),'literal_frame_recurrence_checks':checks,'observed_nonheld_labels':len(times),'known_support':27,'one_82cycle_max_incidence':cap,'per_body_ceiling_sum':body_ceiling,'analytic_19_universal_cap':(sum(lengths)-len(lengths))//82+len(lengths),'all_label_time_sets':{str(x):sorted(T) for x,T in times.items()}}

def main():
    t=time.monotonic();tiny=tiny_oracles();physical=physical_plant()
    result={'status':'PASS_SYNTHETIC_ONLY' if tiny['all_cycle_floors_sound'] and tiny['all_partition_bounds_sound'] and physical['one_82cycle_max_incidence']<=physical['per_body_ceiling_sum'] else 'FAIL','scope':'synthetic only; no actual inputs, numerical archives, private fixture, ninth body, or corpus read','theorem':'for each cycle C of length L, support >= max_r #{x in C:r in T_x mod L}; for every fixed r these labels require distinct positions r-a_x','tiny_controls':tiny,'physical_plant':physical,'analytic_no_go_for_actual':'The partition-minimized incidence lower bound is at most its admissible single 82-cycle candidate. Across 8 nonempty bodies and 914 events that candidate is at most floor((914-8)/82)+8=19, below the independently certified existing >=20 bound; no actual screen can improve that result.','elapsed_seconds':round(time.monotonic()-t,3)}
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result,indent=2))
    if result['status']!='PASS_SYNTHETIC_ONLY':raise SystemExit(1)
if __name__=='__main__':main()
