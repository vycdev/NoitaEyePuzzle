"""Independent step179 auditor; does not import study.py or historical evaluators."""
from collections import defaultdict, deque
import copy
import datetime as dt
import hashlib
from itertools import combinations, permutations
import json
import math
import os
from pathlib import Path
import subprocess
import time

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
def raw(x): return json.dumps(x,separators=(',',':'),ensure_ascii=False).encode()
def sha(x): return hashlib.sha256(x).hexdigest()
def read(n): return json.loads((OUT/n).read_text())
def save(n,x): (OUT/n).write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n')
def clock(stage):
    now=dt.datetime.now(dt.timezone.utc); elapsed=(now-dt.datetime.fromisoformat('2026-10-29T16:02:18+00:00')).total_seconds()
    assert elapsed<10800
    row=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=elapsed,remaining_seconds=10800-elapsed)
    with (OUT/'CLOCK.jsonl').open('a') as f: f.write(json.dumps(row)+'\n')
    print(json.dumps(row),flush=True)

def compose(a,b): return [a[x] for x in b]
def factors(k,m):
    if k.get('pairs') is not None: return k['pairs']
    inv=[k['S'].index(x) for x in range(len(k['D']))]; out=[]
    for u in k['U']:
        target=compose(inv,u); row=list(range(len(u))); pairs=[]
        for x,y in enumerate(target):
            if row[x]!=y:
                j=row.index(y); pairs.append([x,j]); row[x],row[j]=row[j],row[x]
        assert row==target and (m-len(pairs))%2==0
        while len(pairs)<m: pairs.extend([[0,1],[0,1]])
        out.append(pairs)
    return out

def transcript(k,p):
    n=p['N']; ident=list(range(n)); R=k['r']
    assert sorted(k['D'])==ident and sorted(k['S'])==ident and len(set(R))==p['A']
    assert len(k['U'])==p['A']
    for a,pairs in enumerate(k['pairs']):
        assert len(pairs)==p['m']
        row=k['S'][:]
        for x,y in pairs:
            assert x!=y and 0<=x<n and 0<=y<n
            row[x],row[y]=row[y],row[x]
        assert row==k['U'][a]
        assert all(row[q]!=R[a] for q in R)
    if p['cell'].startswith('uniform'):
        q=0; seen=set()
        while q not in seen: seen.add(q); q=k['S'][q]
        assert q==0 and len(seen)==n and not set(compose(k['S'],R))&set(R)

def encode(k,word):
    # Physical push of each card from old site q to new site U^-1(q).
    d=list(k['D']); out=[]; inverse=[]
    for u in k['U']:
        inv=[0]*len(u)
        for new,old in enumerate(u): inv[old]=new
        inverse.append(inv)
    for a in word:
        out.append(d[k['r'][a]]); nextdeck=[None]*len(d)
        for old,label in enumerate(d): nextdeck[inverse[a][old]]=label
        d=nextdeck
    return out

def forward_queries(k,p):
    n=p['N']; Q=[set() for _ in k['r']]; initial=set(); visits=0
    for b in p['known']:
        prefix=list(range(n))
        for a,c in zip(b['pt'],b['ct']):
            site=prefix[k['r'][a]]; assert k['D'][site]==c; initial.add(site)
            prefix=compose(prefix,k['U'][a])
        for j,letter in enumerate(b['pt']):
            suffix=list(range(n))
            for later in b['pt'][j+1:]:
                Q[letter].add(suffix[k['r'][later]]); visits+=1
                suffix=compose(suffix,k['U'][later])
    return Q,initial,visits

def closure_certificate(k,common):
    parent={r:(None,a) for a,r in enumerate(k['r'])}; queue=deque(parent)
    while queue:
        q=queue.popleft()
        for a in common:
            v=k['U'][a][q]
            if v not in parent: parent[v]=(q,a); queue.append(v)
    return [dict(site=q,parent=parent[q][0],letter=parent[q][1]) for q in sorted(parent)]

def shortest(left,right,limit):
    # Set-based breadth layers, independent of FIFO predecessor implementation.
    layer=set(zip(left['r'],right['r'])); seen=set(); depth=0
    while layer:
        if any(left['D'][x]!=right['D'][y] for x,y in layer): return depth+1
        seen|=layer; following={(u[x],v[y]) for x,y in layer for u,v in zip(left['U'],right['U'])}
        layer=following-seen; depth+=1
        assert depth<=limit
    return None

def verify_bfs(k,l,r):
    expected=shortest(k,l,len(k['D'])**2)
    if r['status']=='DIFFERENT':
        assert expected==len(r['word'])==r['minimum_length']
        a,b=encode(k,r['word']),encode(l,r['word'])
        assert [a,b]==r['outputs'] and a[-1]!=b[-1]
    elif r['status']=='EQUIVALENT':
        assert expected is None
        C=set(map(tuple,r['closure'])); assert set(zip(k['r'],l['r']))<=C
        assert all(k['D'][x]==l['D'][y] for x,y in C)
        assert all((u[x],v[y]) in C for x,y in C for u,v in zip(k['U'],l['U']))
        assert sha(raw(sorted(C)))==r['certificate_sha256']
    else: assert r['status']=='UNKNOWN'

def tiny_injection():
    # Fixed common action reaches all sites from a fixed reader; varying D/U
    # yields 4 legal keys, all6 pairs distinguished. No multiplication premise.
    keys=[]
    for D in ([0,1,2],[0,2,1]):
        for u in permutations(range(3)):
            if all(u[q]!=1 for q in (0,1)):
                keys.append(dict(D=list(D),r=[0,1],U=[[1,2,0],list(u)]))
    assert len(keys)==4
    for k,l in combinations(keys,2): assert shortest(k,l,9) is not None
    return dict(keys=4,pairs=6,all_distinguished=True)

def main():
    start=time.monotonic(); clock('before_independent_validation')
    frozen=read('protocol.json'); assert sha((OUT/'protocol.json').read_bytes())==(OUT/'protocol.sha256').read_text().split()[0]
    e=os.environ.copy(); e.update(NOITA_DATA_ROOT=str(ROOT),UV_THREADPOOL_SIZE='1',TMPDIR=str(OUT/'generated/tmp'),XDG_CACHE_HOME=str(OUT/'generated/cache'))
    data=json.loads(subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'regenerate.cjs')],cwd=ROOT,env=e,capture_output=True,text=True,check=True).stdout)
    historical={r['id']:r for r in read('CLASS_COUNTS.json')['cases']}; census={r['id']:r for r in read('CENSUS.json')['cases']}
    rows=[]; injections=[]; witnesses=[]; totals=defaultdict(int)
    for item in data['rows']:
        p=item['packet']; k=item['key']; k['pairs']=factors(k,p['m']); transcript(k,p)
        c=historical[p['id']]; Q,initial,visits=forward_queries(k,p)
        assert visits==c['counts']['query_visits'] and sorted(initial)==c['counts']['initial_query_sites']
        counts=[]; allchoices=[]
        for a,pairs in enumerate(k['pairs']):
            suffix=list(range(p['N'])); needed=[None]*len(pairs)
            for j in range(len(pairs)-1,-1,-1):
                needed[j]={suffix[q] for q in Q[a]}; x,y=pairs[j]
                # tau_j composed suffix: exchange VALUES, not inputs.
                suffix=[y if q==x else x if q==y else q for q in suffix]
            old=c['counts']['letters'][a]
            assert sorted(Q[a])==old['action_query_sites'] and list(map(len,needed))==old['layer_query_sizes']
            free=[j for j,(x,y) in enumerate(pairs) if x not in needed[j] and y not in needed[j]]
            assert free==old['free_layers']
            selected=min(free,key=lambda j:(len(needed[j]),j)) if free else None
            assert selected==old['selected_layer']; choices={}
            if selected is None: choices[tuple(k['U'][a])]=None
            else:
                outside=sorted(set(range(p['N']))-needed[selected])
                for pair in combinations(outside,2):
                    row=k['S'][:]
                    for j,(x,y) in enumerate(pairs):
                        if j==selected: x,y=pair
                        row[x],row[y]=row[y],row[x]
                    if all(row[q]!=k['r'][a] for q in k['r']): choices[tuple(row)]=pair
                assert all(all(row[q]==k['U'][a][q] for q in Q[a]) for row in choices)
            assert len(choices)==old['distinct_actions']; counts.append(len(choices)); allchoices.append(choices)
        exact=math.factorial(p['N']-len(initial))*math.prod(counts)
        assert str(exact)==c['counts']['exact_restricted_class_count']
        common=[a for a,choices in enumerate(allchoices) if len(choices)==1]
        cert=closure_certificate(k,common)
        assert all(all(list(row)==k['U'][a] for row in allchoices[a]) for a in common)
        full=len(cert)==p['N']
        injections.append(dict(id=p['id'],common_letters=common,common_letter_text=[p['alphabet'][a] for a in common],
            closure=cert,closure_sites=len(cert),full=full,
            certified_functional_class_lower_count=str(exact) if full else '1',
            log2_certified_functional_class_lower_count=math.log2(exact) if full else 0,
            proof='Any functional equivalence induces g=D_right^-1 D_left. Fixed readers and fixed common actions force g to fix their full closure, hence g=id. Then D matches, and all actions match on the fully reachable sites. Distinct restricted tuples therefore have distinct transducers.'))
        # Independently replay the jointly combined certificate too, not just
        # the one-letter menu. This uses all selected letters simultaneously.
        joint=copy.deepcopy(k)
        for a,choices in enumerate(allchoices):
            change=next(((row,pair) for row,pair in choices.items() if list(row)!=k['U'][a]),None)
            if change:
                row,pair=change; j=c['counts']['letters'][a]['selected_layer']
                joint['U'][a]=list(row); joint['pairs'][a][j]=list(pair)
        unused=c['counts']['unqueried_initial_sites']
        if len(unused)>=2:
            x,y=unused[:2]; joint['D'][x],joint['D'][y]=joint['D'][y],joint['D'][x]
        assert sha(raw({s:joint[s] for s in ('D','S','r','U')}))==c['joint_combination_key_sha256']
        transcript(joint,p); assert all(encode(joint,b['pt'])==b['ct'] for b in p['known'])
        if p['id']=='main_0_0':
            g=[(q+7)%83 for q in range(83)]; inv=[g.index(q) for q in range(83)]
            gauge=copy.deepcopy(k)
            gauge['D']=[k['D'][inv[q]] for q in range(83)]
            gauge['r']=[g[q] for q in k['r']]
            gauge['S']=[g[k['S'][inv[q]]] for q in range(83)]
            gauge['U']=[[g[u[inv[q]]] for q in range(83)] for u in k['U']]
            gauge['pairs']=[[[g[x],g[y]] for x,y in ps] for ps in k['pairs']]
            transcript(gauge,p); assert all(encode(gauge,b['pt'])==b['ct'] for b in p['known'])
            verify_bfs(k,gauge,read('REHEARSAL.json')['negative_control'])
        keys=[]
        for desc in c['menu']:
            v=copy.deepcopy(k)
            if desc['kind']=='initial_deck':
                x,y=desc['sites']; v['D'][x],v['D'][y]=v['D'][y],v['D'][x]
            elif desc['kind']=='layer':
                a,j=desc['letter'],desc['layer']; v['pairs'][a][j]=desc['pair']; row=v['S'][:]
                for x,y in v['pairs'][a]: row[x],row[y]=row[y],row[x]
                v['U'][a]=row
            sig=raw({s:v[s] for s in ('D','S','r','U')})
            assert sha(sig)==c['menu_key_sha256'][len(keys)]
            transcript(v,p)
            assert all(encode(v,b['pt'])==b['ct'] for b in p['known'])
            keys.append(v)
        primary=read('generated/'+p['id']+'.census.json'); words=primary['probes']; response=[]
        for v in keys: response.append([encode(v,w) for w in words])
        assert response==primary['response_table'] and sha(raw(response))==primary['response_table_sha256']
        signatures=[sha(raw(r)) for r in response]
        assert signatures==primary['signature_sha256']
        assert len(set(signatures))==primary['distinct_signatures']
        for r in primary['pairs']:
            verify_bfs(keys[r['left']],keys[r['right']],r)
            if r['status']=='DIFFERENT': witnesses.append(dict(id=p['id'],**{q:r[q] for q in ('left','right','word','word_length','outputs','expanded','discovered','certificate_sha256')}))
        chosen=primary['greedy_probes']
        for i,j in combinations(range(len(keys)),2):
            if signatures[i]!=signatures[j]: assert any(response[i][q]!=response[j][q] for q in chosen)
        totals['training_characters']+=len(keys)*1027
        totals['probe_characters']+=len(keys)*sum(map(len,words))
        totals['bfs_calls']+=len(primary['pairs']); totals['keys']+=len(keys)
        rows.append(dict(id=p['id'],keys=len(keys),exact_m_transcripts=len(keys)*p['A'],
            training_bodies=len(keys)*9,probe_words=len(keys)*len(words),
            independently_checked_shortest_witnesses=sum(r['status']=='DIFFERENT' for r in primary['pairs']),
            all_pass=True))
        clock('independent_checkpoint_'+p['id'])
    tiny=tiny_injection()
    # Gauge and invisible-completion fixture invariants are rechecked without primary BFS.
    capability=read('CAPABILITY.json')
    for f in capability['fixtures']: verify_bfs(f['left'],f['right'],f['site_bfs'])
    save('INJECTION_CERTIFICATES.json',dict(cases=injections,tiny_injection_control=tiny,
        scope='Restricted known-key constructive families only; not the full legal key support or prior.'))
    save('WITNESSES.json',dict(witnesses=witnesses,scope='Shortest for each named pair; not globally shortest teaching suites.'))
    save('VALIDATION.json',dict(verdict='PASS',cases=rows,totals=dict(totals),capability_fixtures=len(capability['fixtures']),
        full_restricted_family_injection_certificates=sum(r['full'] for r in injections),
        independently_replayed_joint_controls=12,independently_replayed_full_gauge_control=True,
        additional_control_characters=13*1027,
        historical_inputs_authenticated=len(data['rows']),no_heldout_comparison=True,
        seconds=time.monotonic()-start,validator_sha256=sha(Path(__file__).read_bytes())))
    clock('independent_validation_complete')

if __name__=='__main__':
    try: main()
    except Exception as exc:
        import traceback
        save('VALIDATION_STOP_WITNESS.json',dict(error=repr(exc),traceback=traceback.format_exc()))
        raise
