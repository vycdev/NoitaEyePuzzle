"""Independent saved-call census and card-position replay; imports no solver."""
from cdrag985_common import *
from engrt949_model import order

def parse_input(path):
    it=iter(map(int,path.read_text().split()))
    N,A,ri,B,domain,canonical= [next(it) for _ in range(6)]
    cap,limit,front,maxhits,escape,maxescape,fault=[next(it) for _ in range(7)]
    lens=[next(it) for _ in range(B)];crib=[]
    for _ in range(B):crib.append([next(it) for _ in range(next(it))])
    target=[next(it) for _ in range(B)];ct=[]
    for n in lens:ct.append([next(it) for _ in range(n)])
    allowed=[[next(it) for _ in range(N)] for _ in range(N)] if next(it) else None
    fixed=[next(it) for _ in range(6)]
    truth=None
    if next(it):
        truth=dict(plaintext=[[next(it) for _ in range(n)] for n in lens],word=[next(it) for _ in range(6)],q=[next(it) for _ in range(N)])
    nw=next(it)
    # Count vocabulary bytes and tokens independently, without reconstructing a trie.
    for _ in range(nw):
        for _ in range(next(it)):next(it)
    assert next(it,None) is None
    return dict(N=N,A=A,rule=RULES[ri],B=B,domain=domain,canonical=canonical,cap=cap,frontier=front,maxhits=maxhits,escape=escape,escape_bound=maxescape,fault=fault,lens=lens,crib=crib,target=target,ct=ct,allowed=allowed,fixed=fixed,truth=truth,words=nw)

def position_physical(text,w,q,rule,A,N):
    assert sorted(q)==list(range(N))
    readers=[N*a//A for a in range(A)]
    supports=[readers[:14],[p for p in range(N) if p not in readers][:13]]
    swaps=[]
    for a in range(A):
        v=list(range(N))
        for support in supports:
            if len(support)<2:continue
            perm=order(rule,len(support),a,w)
            for j in range(0,min(6,len(support))-1,2):
                x,y=support[perm[j]],support[perm[j+1]];v[x],v[y]=v[y],v[x]
        swaps.append(v)
    labels=[q.index(p) for p in range(N)];result=[]
    for body in text:
        positions=list(range(N));emitted=[]
        for t,a in enumerate(body):
            assert 0<=a<A
            shift=sum(x+1 for x in body[max(0,t-3):t])
            site=readers[(a+shift)%A]
            emitted.append(labels[positions.index(site)])
            positions=[(p-1)%N for p in positions]
            if t>=3:positions=[swaps[body[t-3]][p] for p in positions]
        result.append(emitted)
    return result

def reduced_oracle(x):
    """Enumerate finite keys/naming; decoder independently uses card positions."""
    N,A,rule=x['N'],x['A'],x['rule'];allowed=x['allowed'];ct=x['ct']
    free=[c for c in range(N) if sum(allowed[c])>1];base=[row.index(1) if sum(row)==1 else -1 for row in allowed]
    sites=[p for p in range(N) if p not in base];out=set()
    readers=[N*a//A for a in range(A)];bank={p:a for a,p in enumerate(readers)}
    for word in itertools.product(range(x['domain']),repeat=6):
        supports=[readers[:14],[p for p in range(N) if p not in readers][:13]];swaps=[]
        for a in range(A):
            sw=list(range(N))
            for support in supports:
                if len(support)<2:continue
                perm=order(rule,len(support),a,word)
                for j in range(0,min(6,len(support))-1,2):
                    p,r=support[perm[j]],support[perm[j+1]];sw[p],sw[r]=sw[r],sw[p]
            swaps.append(sw)
        for perm in itertools.permutations(sites):
            q=base[:]
            for c,p in zip(free,perm):q[c]=p
            if any(not allowed[c][q[c]] for c in range(N)):continue
            text=[];valid=True
            for row,crib in zip(ct,x['crib']):
                pos=list(range(N));body=[]
                for t,c in enumerate(row):
                    p=pos[q[c]]
                    if p not in bank:valid=False;break
                    a=(bank[p]-sum(v+1 for v in body[-3:]))%A
                    if t<len(crib) and a!=crib[t]:valid=False;break
                    body.append(a);pos=[(v-1)%N for v in pos]
                    if t>=3:pos=[swaps[body[t-3]][v] for v in pos]
                if not valid:break
                text.append(body)
            if valid:out.add((word,tuple(q),tuple(tuple(v) for v in text)))
    return out

def recount():
    clock('stage5_recount_before');t0=time.monotonic()
    receipts=[json.loads(s) for s in (R/'CALLS.jsonl').read_text().splitlines()]
    assert len({x['name'] for x in receipts})==len(receipts)
    rows=[];chars=0;keys=0;total_growth=0;statuses=collections.Counter();pilot_status=collections.Counter()
    for r in receipts:
        name=r['name'];inp=G/f'calls/{name}.in';out=G/f'calls/{name}.jsonl'
        assert sha(inp)==r['input_sha256'] and sha(out)==r['output_sha256']
        x=parse_input(inp);raw=[json.loads(s) for s in out.read_text().splitlines()]
        native=raw[-1];hits=[z for z in raw if z.get('hit')];growth=[z for z in raw if z.get('growth')]
        assert native==r['native'] and growth==r['growth'] and len(hits)==native['hits']
        assert x['cap']==r['cap'] and x['frontier']==r['frontier_cap'] and x['words']==r['vocab_words']
        assert all(z['frontier']<=x['frontier'] for z in growth)
        for g in growth:
            assert len(g['body_expansions'])==x['B']
            assert g['truth_text_rank'] is None or g['truth_text_rank']<=g['generated']
            assert g['truth_key_rank'] is None or g['truth_key_rank']<=g['generated']
            if not g['complete_level']:assert g['rank_censored']
        correct=[]
        for h in hits:
            assert position_physical(h['plaintext'],h['word'],h['q'],x['rule'],x['A'],x['N'])==x['ct'],name
            assert all(a[:len(b)]==b for a,b in zip(h['plaintext'],x['crib']))
            if x['allowed']:assert all(x['allowed'][c][p] for c,p in enumerate(h['q']))
            assert all(w<0 or w==h['word'][j] for j,w in enumerate(x['fixed']))
            keys+=1;chars+=sum(map(len,h['plaintext']))
            if x['truth']:correct.append(sum(a==b for row,tr in zip(h['plaintext'],x['truth']['plaintext']) for a,b in zip(row,tr)))
        oracle=None
        if name.startswith('control_'):
            expected=reduced_oracle(x);actual={signature(h) for h in hits};assert expected==actual
            ref=[json.loads(s) for s in (G/f'controls/{name}_976.jsonl').read_text().splitlines()]
            other={(tuple(z['w']),tuple(z['q']),tuple(tuple(a) for a in z['text'])) for z in ref[:-1]}
            assert other==expected and ref[-1]['exhaustive']
            oracle=dict(keys=len(expected),tuples=(x['domain']**6)*math.factorial(sum(sum(row)>1 for row in x['allowed'])),set_sha256=digest(sorted(expected)))
        if name.startswith('pilot_'):
            pilot_status[native['status']]+=1
            p=next(z for z in read(R/'PILOT985.json')['rows'] if z['name']==name)
            assert p['all_correct']==correct
            assert p['exact_selected']==bool(correct and correct[0]==1027)
            if name.endswith('_wrong1x_corrected'):
                correction=read(R/'CONTROL_ADAPTER_CORRECTION985.json')
                sel=next(z for z in correction['selections'] if z['rule']==x['rule'] and z['A']==x['A'])
                menu=read(OG/'MENU.json')['alphabets'][str(x['A'])][sel['index']]
                assert menu['id']==sel['entry']
                expected=[[ALPH[x['A']].index(c) for c in text[:n]] for text,n in zip(menu['prefixes'],OPEN)]
                assert x['crib']==expected==sel['crib'] and list(map(len,x['crib']))==OPEN
        statuses[native['status']]+=1;total_growth+=len(growth)
        rows.append(dict(name=name,status=native['status'],keys=len(hits),growth_rows=len(growth),correct=correct,oracle=oracle,hashes_match=True,physical_reencryption=True))
    pins=read(R/'PINS.json');changed=[]
    for path,pin in pins['files'].items():
        if sha(path)!=pin['sha256']:changed.append(path)
    assert not changed,changed
    freeze=read(R/'PILOT_FREEZE985.json')
    for path,pin in freeze['files'].items():assert sha(ROOT/path)==pin,path
    assert sha(G/'drag985')==freeze['binary_sha256']
    assert not pins['missing'],pins['missing']
    vocab=read(R/'VOCAB.json');sets={}
    for v in vocab['lists']:
        path=ROOT/v['path'];assert sha(path)==v['sha256']
        words=path.read_text().splitlines();assert len(words)==len(set(words))==v['actual']
        sets[v['A'],str(v['requested'])]=set(words)
    specs=read(ROOT/'results/marathon68_980_20261103/PILOT_FREEZE980.json')['shapes']
    for row in vocab['coverage']:
        rule,alpha,pi=row['plant'].split('_');A=int(alpha[1:]);_,answer=plant(row['plant']);shape=specs[row['shape']];tokens=[]
        for b,(text,stop) in enumerate(zip(answer['source']['text'],shape)):
            pos=0
            while pos<len(text):
                if text[pos]==' ':pos+=1;continue
                start=pos
                while pos<len(text) and text[pos]!=' ':pos+=1
                if pos>OPEN[b] and start<stop:tokens.append(text[start:pos])
        assert len(tokens)==row['tokens']
        for size in ['2000','8000','32000']:
            assert sum(token in sets[A,size] for token in tokens)==row['sizes'][size]['covered']
    null_checks=[]
    def pattern(v):
        labels={};return [labels.setdefault(a,len(labels)) for a in v]
    for rule,A in read(R/'PILOT_FREEZE985.json')['cells']:
        parent,answer=plant(f'{rule}_A{A}_0');parent=parent['ciphertext']
        null=read(OG/f'inputs/{rule}_A{A}_0_null0.json');nc=null['ciphertext'];cert=null['certificate']
        assert cert['label']=='NULL_CERTIFIED'
        for b,n in enumerate(OPEN):
            assert len(parent[b])==len(nc[b])
            assert parent[b][:n+1]==nc[b][:n+1]
            assert collections.Counter(parent[b])==collections.Counter(nc[b])
            assert all(x!=y for x,y in zip(nc[b],nc[b][1:]))
        relations=0
        for witness in cert['witnesses']:
            b,d=witness['body_pair'];s,t=witness['starts'];n=witness['length']
            assert pattern(nc[b][s:s+n])==pattern(nc[d][t:t+n])
            assert pattern(nc[b][s:s+n])==pattern(parent[b][s:s+n])
            relations+=1
        for b,s,d,t,n in answer['source']['pairs']+answer['source']['contexts']:
            assert pattern(nc[b][s:s+n])==pattern(nc[d][t:t+n]);relations+=1
        null_checks.append(dict(rule=rule,A=A,relations=relations,opening_and_fork=True,histograms=True,no_doubles=True,protected_witness_patterns=True))
    controls=read(R/'CONTROLS.json')
    for path,pin in read(R/'PIN_SUPPLEMENT985.json')['files'].items():assert sha(ROOT/path)==pin['sha256']
    # Twelve972 and twelve976 reference solver calls are counted independently
    # from the39 adapter control calls and84 development calls.
    ref972=len(controls['complete_set_cases'])+int((R/'ADAPTER_CONTROL985.json').exists());ref976=len(list((G/'controls').glob('*_976.jsonl')))
    assert ref972==ref976==13
    result=dict(status='PASS',adapter_calls=len(rows),reference972_calls=ref972,reference976_calls=ref976,total_solver_calls=len(rows)+ref972+ref976,adapter_statuses=dict(statuses),pilot_statuses=dict(pilot_status),growth_rows=total_growth,witnesses=keys,witness_characters=chars,rows=rows,null_checks=null_checks,all_predecessor_pins_unchanged=True,production_binary_and_frozen_scripts_unchanged=True,gate_calls=0,eye_calls=0,eye_parent_null_calls=0,rank_validation='Numerical consistency and sealed native-row agreement; stopped frontier states are not independently replayed or dumped. Reduced full-set controls validate the exact mechanics.',notes='Independent card-position encoder, independent finite tuple census, hash/row/status/answer recount. Imports no search engine. Capped frontiers remain lower bounds, not empty sets.')
    write(R/'RECOUNT.json',result);charge('independent_recount',time.monotonic()-t0);clock('stage5_recount_checkpoint',calls=result['total_solver_calls'],witnesses=keys,characters=chars)
if __name__=='__main__':recount()
