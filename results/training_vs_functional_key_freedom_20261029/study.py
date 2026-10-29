"""Step179 constructive study. One worker, no solver, only twelve authenticated tags.

All primary algorithms below are new implementations. Historical audit/verify
modules are read as preparation, never imported or executed.
"""
from __future__ import annotations
import argparse
from collections import deque, Counter, defaultdict
import copy
import datetime as dt
import hashlib
from itertools import combinations, product
import json
import math
import os
from pathlib import Path
import subprocess
import time

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
START=dt.datetime.fromisoformat('2026-10-29T16:02:18+00:00')
GEN=OUT/'generated'
MAX_ALTERNATIVES=128
PAIR_CAP=83*83
PLANT_CAP=60_000_000

def digest(b): return hashlib.sha256(b).hexdigest()
def packed(x): return json.dumps(x,separators=(',',':'),ensure_ascii=False).encode()
def save(name,x):
    (OUT/name).write_text(json.dumps(x,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
def clock(stage):
    now=dt.datetime.now(dt.timezone.utc); elapsed=(now-START).total_seconds()
    row=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=elapsed,
             remaining_seconds=10800-elapsed,basis='UTC elapsed, conservative on owner-declared never-sleep Mac')
    with (OUT/'CLOCK.jsonl').open('a') as f: f.write(json.dumps(row)+'\n')
    print(json.dumps(row),flush=True)
    assert elapsed<10800,'three-hour hard cap'
    return elapsed

def regenerate():
    e=os.environ.copy()
    for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'): e[v]='1'
    e.update(TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'),PYTHONDONTWRITEBYTECODE='1',NOITA_DATA_ROOT=str(ROOT))
    r=subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'regenerate.cjs')],cwd=ROOT,env=e,capture_output=True,text=True,check=True,timeout=120)
    return json.loads(r.stdout)

def compose(a,b): return [a[q] for q in b]
def inverse(p):
    q=[0]*len(p)
    for i,x in enumerate(p): q[x]=i
    return q
def swaps_action(S,pairs):
    row=list(S)
    for x,y in pairs: row[x],row[y]=row[y],row[x]
    return row
def factor(k,m):
    if k.get('pairs') is not None: return copy.deepcopy(k['pairs'])
    inv=inverse(k['S']); allpairs=[]
    for U in k['U']:
        target=compose(inv,U); current=list(range(len(U))); pairs=[]
        for i,wanted in enumerate(target):
            if current[i]!=wanted:
                j=current.index(wanted); pairs.append([i,j]); current[i],current[j]=current[j],current[i]
        assert current==target and len(pairs)<=m and (m-len(pairs))%2==0
        pairs.extend([[0,1],[0,1]]*((m-len(pairs))//2)); allpairs.append(pairs)
    return allpairs

def physical(k,word):
    """Independent encoder: move labeled cards via inverse pull actions."""
    positions=inverse(k['D']); moves=[inverse(u) for u in k['U']]; out=[]
    for a in word:
        out.append(positions.index(k['r'][a]))
        positions=[moves[a][p] for p in positions]
    return out

def deck_encode(k,word):
    deck=list(k['D']); out=[]
    for a in word:
        out.append(deck[k['r'][a]])
        deck=compose(deck,k['U'][a])
    return out

def cycle_count(p):
    remaining=set(range(len(p))); count=0
    while remaining:
        q=min(remaining); count+=1
        while q in remaining: remaining.remove(q); q=p[q]
    return count

def legality(k,p):
    n=p['N']; R=k['r']; target=list(range(n))
    assert sorted(k['D'])==target and sorted(k['S'])==target and len(set(R))==len(R)
    assert len(R)==p['A'] and all(0<=r<n for r in R)
    assert all(sorted(u)==target for u in k['U'])
    assert all(u[r]!=R[a] for a,u in enumerate(k['U']) for r in R)
    ps=k['pairs']; assert all(len(row)==p['m'] for row in ps)
    for pairs,u in zip(ps,k['U']):
        assert all(0<=x<n and 0<=y<n and x!=y for x,y in pairs)
        assert swaps_action(k['S'],pairs)==u
    inv=inverse(k['S']); distances=[n-cycle_count(compose(inv,u)) for u in k['U']]
    assert all(d<=p['m'] and (p['m']-d)%2==0 for d in distances)
    if p['cell'].startswith('uniform'):
        assert cycle_count(k['S'])==1 and not set(compose(k['S'],R))&set(R)
    return distances

def trace(k,p):
    """Expand every output dependency, including every repeated letter use."""
    queries=[set() for _ in k['r']]; initial=set(); visits=0
    for body in p['known']:
        pt=body['pt']
        for t,a in enumerate(pt):
            site=k['r'][a]
            for at in range(t-1,-1,-1):
                b=pt[at]; queries[b].add(site); site=k['U'][b][site]; visits+=1
            assert k['D'][site]==body['ct'][t]; initial.add(site)
    return queries,initial,visits

def restricted(k,p):
    queries,initial,visits=trace(k,p); n=p['N']; lists=[]; letters=[]; total=math.factorial(n-len(initial))
    for a,pairs in enumerate(k['pairs']):
        needed=[set() for _ in pairs]
        for input_site in queries[a]:
            site=input_site
            for j in range(len(pairs)-1,-1,-1):
                needed[j].add(site); x,y=pairs[j]
                site=y if site==x else x if site==y else site
            assert k['S'][site]==k['U'][a][input_site]
        free=[j for j,(x,y) in enumerate(pairs) if not ({x,y}&needed[j])]
        selected=min(free,key=lambda j:(len(needed[j]),j)) if free else None
        choices=[]; actions=set(); outside=[]
        if selected is not None:
            outside=sorted(set(range(n))-needed[selected])
            for x,y in combinations(outside,2):
                ps=copy.deepcopy(pairs); ps[selected]=[x,y]; action=swaps_action(k['S'],ps)
                assert all(action[q]==k['U'][a][q] for q in queries[a])
                if any(action[r]==k['r'][a] for r in k['r']): continue
                signature=tuple(action)
                if signature not in actions:
                    actions.add(signature); choices.append(dict(pair=[x,y],action=action))
            assert tuple(k['U'][a]) in actions
        else: choices=[dict(pair=None,action=k['U'][a])]; actions={tuple(k['U'][a])}
        assert len(actions)==len(choices)
        total*=len(choices); lists.append(choices)
        letters.append(dict(index=a,letter=p['alphabet'][a],action_query_sites=sorted(queries[a]),
            layer_query_sizes=[len(s) for s in needed],layer_query_sha256=digest(packed([sorted(s) for s in needed])),
            free_layers=free,selected_layer=selected,selected_layer_unqueried_sites=outside,
            distinct_actions=len(choices),action_list_sha256=digest(packed(choices))))
    # This is a census on these twelve bases only, not the step174 key cohort.
    reachable=set(k['r']); frontier=list(reachable)
    for q in frontier:
        for u in k['U']:
            if u[q] not in reachable: reachable.add(u[q]); frontier.append(u[q])
    invisible_counts=[sum(all(c['action'][q]==k['U'][a][q] for q in reachable) for c in choices)
                      for a,choices in enumerate(lists)]
    invisible_deck_sites=sorted(set(range(n))-reachable)
    invisible_total=math.factorial(len(invisible_deck_sites))*math.prod(invisible_counts)
    for r,c in zip(letters,invisible_counts): r['equal_on_reachable_actions']=c
    return dict(exact_restricted_class_count=str(total),log2_restricted_class_count=math.log2(total),
                initial_query_sites=sorted(initial),unqueried_initial_sites=sorted(set(range(n))-initial),
                initial_deck_count=str(math.factorial(n-len(initial))),query_visits=visits,letters=letters,
                base_allword_reachable_sites=sorted(reachable),invisible_deck_sites=invisible_deck_sites,
                simple_invisible_subfamily_count=str(invisible_total),log2_simple_invisible_subfamily=math.log2(invisible_total),
                invisible_scope='Exact size of restricted subfamily agreeing with base U and D on base reachable sites; not asserted total all-word-equivalent class when D may move reachable labels.'),lists

def key_signature(k): return packed({s:k[s] for s in ('D','S','r','U')})
def menu(k,p,counts,lists):
    keys=[copy.deepcopy(k)]; descriptors=[dict(kind='base')]; seen={key_signature(k)}
    # The deck choice is reserved first so the full 128-slot action menu cannot exclude it.
    free=counts['unqueried_initial_sites']
    if len(free)>=2:
        v=copy.deepcopy(k); x,y=free[:2]; v['D'][x],v['D'][y]=v['D'][y],v['D'][x]
        keys.append(v); descriptors.append(dict(kind='initial_deck',sites=[x,y])); seen.add(key_signature(v))
    perletter=[[c for c in choices if c['action']!=k['U'][a]] for a,choices in enumerate(lists)]
    for i in range(max(map(len,perletter),default=0)):
        for a,choices in enumerate(perletter):
            if i>=len(choices): continue
            c=choices[i]; v=copy.deepcopy(k); j=counts['letters'][a]['selected_layer']
            v['U'][a]=list(c['action']); v['pairs'][a][j]=list(c['pair']); sig=key_signature(v)
            if sig in seen: continue
            seen.add(sig); keys.append(v); descriptors.append(dict(kind='layer',letter=a,layer=j,pair=c['pair'],rank=i))
            if len(keys)==MAX_ALTERNATIVES+1: return keys,descriptors
    return keys,descriptors

def bfs(left,right,cap=PAIR_CAP,budget=None):
    """Multi-source BFS. Path edges act in reverse chronological word order."""
    n=len(left['D']); parents={}; queue=deque(); depths={}
    for a,pair in enumerate(zip(left['r'],right['r'])):
        if pair not in parents: parents[pair]=(None,a); depths[pair]=0; queue.append(pair)
    expanded=0; visited=[]
    while queue:
        if expanded>=cap or (budget is not None and budget[0]<=0):
            return dict(status='UNKNOWN',expanded=expanded,discovered=len(parents),certificate_sha256=digest(packed(visited)))
        pair=queue.popleft(); x,y=pair; expanded+=1; visited.append(pair)
        if budget is not None: budget[0]-=1
        if left['D'][x]!=right['D'][y]:
            word=[]; q=pair
            while parents[q][0] is not None:
                prev,edge=parents[q]; word.append(edge); q=prev
            word.append(parents[q][1])
            out1=physical(left,word); out2=physical(right,word)
            assert out1!=out2 and out1[-1]!=out2[-1]
            assert out1==deck_encode(left,word) and out2==deck_encode(right,word)
            assert len(word)==depths[pair]+1
            return dict(status='DIFFERENT',expanded=expanded,discovered=len(parents),word=word,
                        word_length=len(word),outputs=[out1,out2],witness_pair=list(pair),
                        minimum_length=len(word),certificate_sha256=digest(packed(visited)))
        for a,(u,v) in enumerate(zip(left['U'],right['U'])):
            nxt=u[x],v[y]
            if nxt not in parents:
                parents[nxt]=(pair,a); depths[nxt]=depths[pair]+1; queue.append(nxt)
    # An independently checkable equal-label invariant, closed under every action.
    closure=sorted(parents)
    assert all(left['D'][x]==right['D'][y] for x,y in closure)
    seen=set(closure)
    assert all((u[x],v[y]) in seen for x,y in closure for u,v in zip(left['U'],right['U']))
    return dict(status='EQUIVALENT',expanded=expanded,discovered=len(parents),closure=[list(q) for q in closure],
                certificate_sha256=digest(packed(closure)))

def gauge(k,g):
    inv=inverse(g); result=copy.deepcopy(k)
    result['D']=[k['D'][inv[q]] for q in range(len(g))]
    result['r']=[g[r] for r in k['r']]
    result['S']=[g[k['S'][inv[q]]] for q in range(len(g))]
    result['U']=[[g[u[inv[q]]] for q in range(len(g))] for u in k['U']]
    if k.get('pairs'): result['pairs']=[[[g[x],g[y]] for x,y in ps] for ps in k['pairs']]
    return result

def state_closure(left,right):
    """Exhaust the complete paired physical decks; independent of site BFS."""
    queue=deque([(tuple(left['D']),tuple(right['D']))]); seen=set(queue); checks=0; equivalent=True
    while queue:
        d,e=queue.popleft()
        for a,(u,v) in enumerate(zip(left['U'],right['U'])):
            checks+=1
            if d[left['r'][a]]!=e[right['r'][a]]: equivalent=False
            pair=tuple(d[q] for q in u),tuple(e[q] for q in v)
            if pair not in seen: seen.add(pair); queue.append(pair)
    return equivalent,len(seen),checks

def exhaustive_shortest(left,right,maxlen):
    for length in range(1,maxlen+1):
        for word in product(range(len(left['r'])),repeat=length):
            if physical(left,word)!=physical(right,word): return length
    return None

def capability():
    start=time.monotonic(); fixtures=[]
    def check(name,k,l,expected=None,depth=7):
        r=bfs(k,l,cap=len(k['D'])**2)
        full,count,checks=state_closure(k,l)
        assert (r['status']=='EQUIVALENT')==full
        exact=exhaustive_shortest(k,l,min(depth,r.get('word_length',depth)))
        if full: assert exact is None
        else: assert exact==r['word_length']
        if expected is not None: assert r['status']==expected
        fixtures.append(dict(name=name,left=k,right=l,site_bfs=r,paired_deck_states=count,
                             full_state_checks=checks,exhaustive_word_max_length=min(depth,r.get('word_length',depth))))
        return r
    # Noncommuting pulls: U0 U1 != U1 U0. A non-palindromic witness detects reversal mistakes.
    k=dict(D=list(range(4)),r=[0,1],S=list(range(4)),U=[[1,2,3,0],[1,0,2,3]])
    l=copy.deepcopy(k); l['U'][1]=[1,0,3,2]
    r=check('noncommuting',k,l,'DIFFERENT')
    wrong=r['word'][:-1][::-1]+r['word'][-1:]
    assert physical(k,wrong)==physical(l,wrong),'fixture must catch reversed-history error'
    check('coordinate_conjugation',k,gauge(k,[2,0,3,1]),'EQUIVALENT')
    k=dict(D=list(range(5)),r=[0],S=list(range(5)),U=[[1,2,3,4,0]])
    l=copy.deepcopy(k); l['U'][0]=[1,2,3,0,4]
    r=check('late_first_distinction',k,l,'DIFFERENT'); assert r['word_length']==5
    assert physical(k,[0]*4)==physical(l,[0]*4)
    # All-word invisible completion in the unreachable component.
    k=dict(D=list(range(5)),r=[0],S=list(range(5)),U=[[1,0,2,3,4]])
    l=copy.deepcopy(k); l['U'][0]=[1,0,3,4,2]; l['D'][2:]=[4,2,3]
    check('truly_invisible_completion',k,l,'EQUIVALENT')
    # Deterministic exhaustive family of all 2-letter permutation actions on three sites.
    from itertools import permutations
    perms=list(map(list,permutations(range(3)))); checks=0
    k=dict(D=[0,1,2],r=[0,1],S=[0,1,2],U=[perms[3],perms[4]])
    for u,v in product(perms,repeat=2):
        l=dict(D=[0,1,2],r=[0,1],S=[0,1,2],U=[u,v]); r=bfs(k,l,cap=9)
        full,_,_=state_closure(k,l)
        assert (r['status']=='EQUIVALENT')==full
        exact=exhaustive_shortest(k,l,r.get('word_length',5)); assert exact==r.get('word_length')
        checks+=1
    # Explicit parity/recipe test: identical pair padding changes no action.
    row=swaps_action([1,2,3,0],[[0,1],[2,3],[2,3]])
    assert row==swaps_action([1,2,3,0],[[0,1]])
    return dict(verdict='PASS',fixtures=fixtures,exhaustive_action_pairs=checks,
                exact_m_padding_check=True,reversed_history_error_detected=True,seconds=time.monotonic()-start)

def prepare(data):
    historical=json.loads((ROOT/'results/known_text_deck_rung_20261029/RESIDUAL.json').read_text())
    old={r['id']:r for r in historical['cases'] if r['id'].startswith('main_')}; prepared=[]; receipts=[]
    for row in data['rows']:
        p=row['packet']; k=row['key']; k['pairs']=factor(k,p['m']); legality(k,p)
        counts,lists=restricted(k,p); prior=old[p['id']]
        for r,s in zip(counts['letters'],prior['letters']):
            assert r['selected_layer']==s['selected_layer']
            assert r['distinct_actions']==s['distinct_legal_actions_in_selected_family']
            assert len(r['action_query_sites'])==s['action_query_sites']
        assert abs(counts['log2_restricted_class_count']-prior['certified_training_key_class_log2_lower_bound'])<1e-10
        assert len(counts['unqueried_initial_sites'])==prior['unqueried_initial_sites']
        keys,desc=menu(k,p,counts,lists)
        for v in keys:
            legality(v,p)
            for body in p['known']:
                assert physical(v,body['pt'])==body['ct']
        # One independently combined choice at EVERY selected letter, plus the deck swap.
        joint=copy.deepcopy(k)
        for a,choices in enumerate(lists):
            choice=next((c for c in choices if c['action']!=k['U'][a]),None)
            if choice:
                j=counts['letters'][a]['selected_layer']; joint['U'][a]=choice['action']; joint['pairs'][a][j]=choice['pair']
        free=counts['unqueried_initial_sites']
        if len(free)>=2:
            x,y=free[:2]; joint['D'][x],joint['D'][y]=joint['D'][y],joint['D'][x]
        legality(joint,p)
        assert all(physical(joint,b['pt'])==b['ct'] for b in p['known'])
        receipt=dict(id=p['id'],cell=p['cell'],language=p['book']['language'],trial=p['trial'],book=p['book'],
                     input=row['authentication'],counts=counts,menu=desc,
                     menu_key_sha256=[digest(key_signature(v)) for v in keys],
                     joint_combination_key_sha256=digest(key_signature(joint)),all_training_replays=True)
        receipts.append(receipt); prepared.append((p,keys,receipt))
        print(json.dumps(dict(prepared=p['id'],menu=len(keys),log2=counts['log2_restricted_class_count'])),flush=True)
    return prepared,receipts

def census_one(p,keys):
    start=time.monotonic(); remaining=[PLANT_CAP]; pairs=[]; probes=set(); results=[]
    for j in range(1,len(keys)):
        r=bfs(keys[0],keys[j],budget=remaining); pairs.append(dict(left=0,right=j,**r)); results.append(r['status'])
        if r['status']=='DIFFERENT': probes.add(tuple(r['word']))
    base_pair_count=len(pairs)
    # Refine response collisions only, in index order. Every added probe has a checked witness.
    equivalent_pairs=set(); unknown_pairs=set()
    for r in pairs:
        if r['status']=='EQUIVALENT': equivalent_pairs.add((r['left'],r['right']))
        if r['status']=='UNKNOWN': unknown_pairs.add((r['left'],r['right']))
    def responses(words): return [[tuple(physical(k,w)) for w in words] for k in keys]
    while True:
        ordered=sorted(probes,key=lambda w:(len(w),w)); response=responses(ordered); groups=defaultdict(list)
        for i,s in enumerate(response): groups[tuple(s)].append(i)
        added=False
        for group in sorted(groups.values(),key=lambda g:g[0]):
            i=group[0]
            for j in group[1:]:
                if (i,j) in equivalent_pairs or (i,j) in unknown_pairs: continue
                r=bfs(keys[i],keys[j],budget=remaining); pairs.append(dict(left=i,right=j,**r))
                if r['status']=='DIFFERENT': probes.add(tuple(r['word'])); added=True; break
                if r['status']=='EQUIVALENT': equivalent_pairs.add((i,j))
                else: unknown_pairs.add((i,j))
            if added: break
        if not added: break
    ordered=sorted(probes,key=lambda w:(len(w),w)); response=responses(ordered)
    signatures=[digest(packed(r)) for r in response]; distinct=len(set(signatures))
    # Greedy deterministic set cover of pairs separated by the complete witness suite.
    required={(i,j) for i in range(len(keys)) for j in range(i+1,len(keys)) if signatures[i]!=signatures[j]}
    partitions=[{(i,j) for i,j in required if response[i][q]!=response[j][q]} for q in range(len(ordered))]
    uncovered=set(required); chosen=[]
    while uncovered:
        best=min(range(len(ordered)),key=lambda q:(-len(partitions[q]&uncovered),len(ordered[q]),ordered[q]))
        assert partitions[best]&uncovered
        chosen.append(best); uncovered-=partitions[best]
    for k,r in zip(keys,response):
        legality(k,p)
        assert all(physical(k,b['pt'])==b['ct'] for b in p['known'])
        assert r==[tuple(deck_encode(k,w)) for w in ordered]
    for r in pairs:
        if r['status']=='DIFFERENT':
            assert physical(keys[r['left']],r['word'])==r['outputs'][0]
            assert physical(keys[r['right']],r['word'])==r['outputs'][1]
    return dict(id=p['id'],cell=p['cell'],language=p['book']['language'],menu_keys=len(keys),
        base_comparisons=base_pair_count,base_different=results.count('DIFFERENT'),base_equivalent=results.count('EQUIVALENT'),
        base_unknown=results.count('UNKNOWN'),all_bfs_calls=len(pairs),all_unknown=sum(r['status']=='UNKNOWN' for r in pairs),
        expansions=PLANT_CAP-remaining[0],expansion_cap=PLANT_CAP,distinct_signatures=distinct,
        log2_distinct_signatures=math.log2(distinct),physical_menu_log2=math.log2(len(keys)),
        probe_count=len(ordered),probe_lengths=dict(sorted(Counter(map(len,ordered)).items())),
        shortest_witness=min((r['word_length'] for r in pairs if r['status']=='DIFFERENT'),default=None),
        longest_shortest_witness=max((r['word_length'] for r in pairs if r['status']=='DIFFERENT'),default=None),
        greedy_probes=chosen,greedy_probe_count=len(chosen),greedy_total_characters=sum(len(ordered[q]) for q in chosen),
        exact_menu_behaviour_classes=not unknown_pairs,
        signature_sha256=signatures,probes=[list(w) for w in ordered],pairs=pairs,
        response_table_sha256=digest(packed(response)),response_table=response,
        training_characters_verified=len(keys)*sum(len(b['pt']) for b in p['known']),
        probe_characters_verified=len(keys)*sum(map(len,ordered)),seconds=time.monotonic()-start)

def main(mode):
    clock('before_'+mode)
    data=regenerate(); cap=capability(); prepared,receipts=prepare(data)
    auth=dict(historical_protocol_sha256=data['historical_protocol_sha256'],inputs=[r['authentication'] for r in data['rows']],
              dependency_reads=data['reads'],no_old_generated_reads=True,only_main_tags=True)
    if mode=='rehearse':
        first=census_one(prepared[0][0],prepared[0][1])
        positive=next(r for r in first['pairs'] if r['status']=='DIFFERENT')
        base=prepared[0][1][0]; negative=bfs(base,gauge(base,[(i+7)%83 for i in range(83)]))
        assert negative['status']=='EQUIVALENT'
        save('REHEARSAL.json',dict(capability=cap,authentication=auth,counts_reproduced=receipts,
            first_packet_census={k:v for k,v in first.items() if k not in ('response_table','pairs')},
            positive_control=positive,negative_control=negative))
        clock('rehearsal_checkpoint')
        protocol=dict(task='step179 training versus functional key freedom',start_utc=START.isoformat(),
            hard_awake_seconds=10800,delivery_reserve_seconds=1200,worker_processes=1,worker_threads=1,
            tags=[r['packet']['id'] for r in data['rows']],synthetic_only=True,no_unknown_key_search=True,
            heldout_comparison=False,max_alternatives=MAX_ALTERNATIVES,
            selected_layer='min(number of layer query sites, layer index) among wholly untouched planted layers',
            selector='Base; reserve first lexicographic two-unused-site initial-deck swap if available; then single-letter replacements round-robin in alphabet INDEX order, each list unordered endpoint pair lexicographic, deduplicated U, skipping base; stop at128 alternatives. No multi-letter choices in menu.',
            bfs='FIFO multi-source readers in alphabet index order, actions in alphabet index order; compare labels before expanding; reverse predecessor edges then append root reader letter; first mismatch is shortest length (tie not claimed lexicographic).',
            per_pair_expansion_cap=PAIR_CAP,per_plant_expansion_cap=PLANT_CAP,
            maximum_pair_calls_per_plant=8256,
            probe_rule='All base witnesses, deduplicated and sorted(length, token word). Refine first same-response group in menu index order with BFS representative/member; add distinguishing witness, restart. Equivalent/UNKNOWN pairs cached. Greedy maximize uncovered separated pairs, tie(length,word).',
            counts='Exact size of chosen Cartesian restricted class; deduplicate actions, include unused-D factorial, exclude83! coordinate gauge. No multiplication of behavioral counts.',
            invisible_subfamily='Compute base reachable-site closure only for these12 plants; count selected actions equal there and arbitrary D permutations outside it. Product is only a certified invisible subfamily, not all equivalences involving reachable-D relabeling.',
            stop_rule='Any input/count/fixture/replay mismatch: STOP with witness. UNKNOWN only if frozen expansion cap exhausted. No retry.',
            capability_rehearsal_seconds=cap['seconds'],first_packet_seconds=first['seconds'],
            bound='At most12*8256*6889 pair expansions; plant cap60 million exceeds full finite bound. Rehearsed first fixed packet; Python FIFO/no numerical pools.',
            code_pins=[dict(path=p.name,sha256=digest(p.read_bytes())) for p in (OUT/'study.py',OUT/'regenerate.cjs')],
            authentication=auth)
        save('protocol.json',protocol); (OUT/'protocol.sha256').write_text(digest((OUT/'protocol.json').read_bytes())+'  protocol.json\n')
        return
    assert mode=='census'
    frozen=json.loads((OUT/'protocol.json').read_text())
    assert digest((OUT/'protocol.json').read_bytes())==(OUT/'protocol.sha256').read_text().split()[0]
    for pin in frozen['code_pins']: assert digest((OUT/pin['path']).read_bytes())==pin['sha256']
    assert auth==frozen['authentication']
    save('AUTHENTICATION.json',auth); save('CAPABILITY.json',cap); save('CLASS_COUNTS.json',dict(cases=receipts))
    summaries=[]
    for p,keys,receipt in prepared:
        assert clock('before_census_'+p['id'])<9600,'delivery reserve reached'
        r=census_one(p,keys); name='generated/'+p['id']+'.census.json'; save(name,r)
        compact={k:v for k,v in r.items() if k not in ('response_table','pairs','probes','signature_sha256')}
        compact.update(probes=r['probes'],greedy_words=[r['probes'][q] for q in r['greedy_probes']],
                       bfs_receipt_path=name,bfs_receipt_sha256=digest((OUT/name).read_bytes()))
        summaries.append(compact); save('CENSUS.json',dict(cases=summaries))
        clock('census_checkpoint_'+p['id'])
        print(json.dumps(compact),flush=True)
    clock('census_complete')

if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('mode',choices=['rehearse','census']); args=ap.parse_args()
    try: main(args.mode)
    except Exception as exc:
        import traceback
        save('STOP_WITNESS.json',dict(mode=args.mode,error=repr(exc),traceback=traceback.format_exc(),utc=dt.datetime.now(dt.timezone.utc).isoformat()))
        raise
