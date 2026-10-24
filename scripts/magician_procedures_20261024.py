"""Finite key-free deck procedure screen; no unknown-key fitting. Python stdlib only."""
from __future__ import annotations
import argparse, collections, csv, functools, gzip, hashlib, itertools, json, math, random, sys, time
from pathlib import Path
from datetime import datetime, timezone

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/magician_procedures_20261024'
GEN=OUT/'generated'
START='2026-10-24T14:35:55Z'
DEADLINE=datetime(2026,10,24,17,35,55,tzinfo=timezone.utc).timestamp()
INPUT='data/derived/messages.json'
INPUT_SHA='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
AZ='ABCDEFGHIJKLMNOPQRSTUVWXYZ'
ALPHABETS={'EN27':AZ+' ', 'FI30':AZ+'ÅÄÖ '}
ALTARS=['ABDMGICRTKEFHJLNOPQSUVWXYZ','ABDMGICKTSEFHJLNOPQRUVWXYZ']
EN_NAMES='AY BEE CEE DEE EE EF GEE AITCH EYE JAY KAY EL EM EN OH PEE CUE AR ESS TEE YOU VEE DOUBLEYOU EX WYE ZED'.split()
FI_NAMES='AA BEE SEE DEE EE ÄF GEE HOO II JII KOO ÄL ÄM ÄN OO PEE KUU ÄR ÄS TEE UU VEE KAKSOISVEE ÄKS YY TSETA'.split()+['RUOTSALAINENOO','ÄÄ','ÖÖ']
SHUFFLES=['in42','out42','in41','out41','monge_over','monge_under','milk','down_under_stack','down_under_queue','under_down_stack','under_down_queue']
RECIPES=['cut_left','cut_right','reverse_top','deal_bottom']+[p+':'+s for s in SHUFFLES for p in ['fixed','power','cut_then','then_cut','conjugate','opposite_conjugate']]
NAMES=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
EN_GRAMS='THE AND ING ION TIO ENT HER FOR THA NTH INT ERE HAT ATE ALL ETH VER TER EST HIS OF TO IN IS IT AS AT ON AN BE BY OR WE YOU THIS THAT WITH EYES WORLD'.split()
FI_GRAMS='STA SSA LLA LLE TTA TÄÄ ÄÄN IST INE NEN SEN TÄN TÄM OLE OVAT ON JA EI SE KUN ETTÄ SILM MAA ILM AAN AIN SIN MIN ME TE'.split()

def utc():return datetime.now(timezone.utc).isoformat()
def guard(end=None):
    if time.time()>=DEADLINE or (end is not None and time.perf_counter()>=end):raise TimeoutError('declared computation deadline')
def sha(b):return hashlib.sha256(b).hexdigest()
def save(name,obj):
    p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf8',newline='\n') as f:json.dump(obj,f,ensure_ascii=True,indent=2);f.write('\n')
def load(name):return json.loads((OUT/name).read_bytes())
def wire_json(obj):return json.dumps(obj,ensure_ascii=True,separators=(',',':'))
def compose(a,b):return bytes(a[i] for i in b)
@functools.lru_cache(maxsize=131072)
def inverse(q):
    out=bytearray(range(256))
    for j,i in enumerate(q):out[i]=j
    return bytes(out)
def power(q,k):
    ans=bytes(range(len(q)));base=q
    while k:
        if k&1:ans=compose(ans,base)
        base=compose(base,base);k//=2
    return ans

def shuffle(deck,name):
    d=list(deck);n=len(d)
    if name.startswith(('in','out')):
        cut=(n+1)//2 if name.endswith('42') else n//2
        a,b=d[:cut],d[cut:]
        if name.startswith('in'):a,b=b,a
        result=[]
        for i in range(max(len(a),len(b))):
            if i<len(a):result.append(a[i])
            if i<len(b):result.append(b[i])
        return result
    if name.startswith('monge'):
        pile=collections.deque()
        for i,x in enumerate(d):
            on_top=(i%2==1) if name=='monge_over' else (i%2==0)
            if on_top:pile.appendleft(x)
            else:pile.append(x)
        return list(pile)
    if name=='milk':
        source=collections.deque(d);pile=[]
        while source:
            pair=[source.popleft()]
            if source:pair.append(source.pop())
            pile=pair+pile
        return pile
    source=collections.deque(d);dealt=[]
    while source:
        if name.startswith('under_down'):
            source.rotate(-1);dealt.append(source.popleft())
        else:
            dealt.append(source.popleft())
            if source:source.rotate(-1)
    return list(reversed(dealt)) if name.endswith('stack') else dealt

def operation(deck,recipe,k):
    d=list(deck);n=len(d);k%=n
    def cut(d,k):k%=n;return d[k:]+d[:k]
    if recipe=='cut_left':return cut(d,k)
    if recipe=='cut_right':return cut(d,-k)
    if recipe=='reverse_top':return d[:k][::-1]+d[k:]
    if recipe=='deal_bottom':return d[k:]+d[:k][::-1]
    p,s=recipe.split(':')
    if p=='fixed':return shuffle(d,s)
    if p=='power':
        for _ in range(k):d=shuffle(d,s)
        return d
    if p=='cut_then':return shuffle(cut(d,k),s)
    if p=='then_cut':return cut(shuffle(d,s),k)
    if p=='conjugate':return cut(shuffle(cut(d,-k),s),k)
    if p=='opposite_conjugate':return cut(shuffle(cut(d,k),s),-k)
    raise ValueError(recipe)

def maps(A):
    rows=[]
    for bookname,book in [('english',AZ),('finnish',AZ+'ÅÄÖ'),('altar_original',ALTARS[0]+('ÅÄÖ' if 'Å' in A else '')),('altar_U7S',ALTARS[1]+('ÅÄÖ' if 'Å' in A else ''))]:
        if any(ch!=' ' and ch not in book for ch in A):continue
        for base,space in itertools.product((0,1),(0,27) if bookname=='english' else (0,27,30)):
            rows.append((f'{bookname}_A{base}_SP{space}',[space if c==' ' else book.index(c)+base for c in A]))
    rows.append(('ASCII_mod83' if 'Å' not in A else 'Latin1_codepoint_mod83',[ord(c)%83 for c in A]))
    if 'Å' not in A:rows.append(('english_name_length',[5 if c==' ' else len(EN_NAMES[AZ.index(c)]) for c in A]))
    rows.append(('finnish_name_length',[len('VÄLILYÖNTI') if c==' ' else len(FI_NAMES[(AZ+'ÅÄÖ').index(c)]) for c in A]))
    return rows

def material():
    identity=bytes(range(83));banks=[];aliases=[];seen={};raw_count=0
    perms={r:{k:bytes(operation(identity,r,k)) for k in range(83)} for r in RECIPES}
    for an,A in ALPHABETS.items():
        for mn,ks in maps(A):
            for r in RECIPES:
                raw_count+=1
                qs=tuple(perms[r][k] for k in ks);sig=(A,qs)
                if sig not in seen:
                    bid=f'B{len(banks)+1:04d}';seen[sig]=bid
                    banks.append(dict(id=bid,alphabet=an,chars=A,recipe=r,map=mn,k=ks,qs=qs))
                aliases.append(dict(alphabet=an,recipe=r,map=mn,bank=seen[sig]))
    decks=[('ascending',identity),('descending',identity[::-1])]
    for s in ['in42','out42','in41','out41']:
        for k in range(1,5):decks.append((f'{s}^{k}',power(bytes(shuffle(identity,s)),k)))
    assert len({d for _,d in decks})==len(decks)
    return banks,aliases,decks,raw_count

def bank_groups(bank,r):
    groups={}
    for ch,q in zip(bank['chars'],bank['qs']):
        groups.setdefault(q,[]).append(ch)
    lookup={}
    for q,chars in groups.items():lookup.setdefault(q[r],[]).append((inverse(q),''.join(sorted(chars))))
    return lookup

def lcp(a,b):
    k=0
    for x,y in zip(a,b):
        if x!=y:break
        k+=1
    return a[:k]

def decode_core(initial,wire,lookup,chars,r,timing,seconds=.25,max_states=10000,max_nodes=100000):
    started=time.perf_counter();end=started+seconds;tested=0
    if timing=='before':
        if initial[wire[0]]!=r:return dict(matched=0,decoded=0,count=1,unique=True,text='',forced='',status='HALT',nodes=0)
        wire=wire[1:];offset=1
    else:offset=0
    states={initial:(1,'','')};matched=0;peak=1
    for value in wire:
        tested+=len(states)
        if tested>max_nodes or len(states)>max_states or time.perf_counter()>end:
            status='UNKNOWN_CAP';break
        if time.time()>=DEADLINE:raise TimeoutError('hard deadline')
        nextstates={}
        for state,(count,text,forced) in states.items():
            for inv,choices in lookup.get(state[value],()):
                ns=state.translate(inv);nt=text+choices[0]
                nf=forced+(choices if len(choices)==1 else '') if len(forced)==len(text) else forced
                nc=count*len(choices)
                if ns in nextstates:
                    c,t,f=nextstates[ns];nextstates[ns]=(c+nc,min(t,nt),lcp(f,nf))
                else:nextstates[ns]=(nc,nt,nf)
        if not nextstates:status='HALT';break
        states=nextstates;matched+=1;peak=max(peak,len(states))
    else:status='COMPLETE'
    count=sum(v[0] for v in states.values());text=min(v[1] for v in states.values())
    forced=None
    for v in states.values():forced=v[2] if forced is None else lcp(forced,v[2])
    if timing=='before' and status=='COMPLETE':
        count*=len(chars);text+=min(chars)
    return dict(matched=matched+offset,decoded=matched,count=count,unique=count==1,text=text,forced=forced,status=status,nodes=tested,peak=peak)

def encrypt_prefix(bank,deck,text,r,timing,include_next=False):
    qs=bank.get('_bychar') or dict(zip(bank['chars'],bank['qs']));d=bytes(deck);out=[]
    for ch in text:
        if timing=='before':out.append(d[r])
        d=compose(d,qs[ch])
        if timing=='after':out.append(d[r])
    if timing=='before' and include_next:out.append(d[r])
    return out

@functools.lru_cache(maxsize=200000)
def score(text):
    if not text:return -100.0
    def s(grams):return sum(len(g)*text.count(g) for g in grams)/len(text)
    return round(max(s(EN_GRAMS),s(FI_GRAMS)),8)

def structural(bank):
    n=len(bank['qs'][0]);parent=list(range(n))
    def find(i):
        while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
        return i
    for q in set(bank['qs']):
        for j,i in enumerate(q):parent[find(i)]=find(j)
    sizes=collections.Counter(find(i) for i in range(n))
    supports=[sizes[find(i)] for i in range(n)]
    fixers=[''.join(ch for ch,q in zip(bank['chars'],bank['qs']) if q[r]==r) for r in range(n)]
    injective=[len({q[r] for q in bank['qs']})==len(bank['chars']) for r in range(n)]
    # Same synthetic action stream checks every read slot; initial relabelings do not change these predicates.
    rng=random.Random(2026102401);d=bytes(range(n));last=None;sample_masks=[0]*n;sample_doubles=[0]*n
    for _ in range(512):
        q=bank['qs'][rng.randrange(len(bank['chars']))];d=compose(d,q)
        for r,x in enumerate(d):
            sample_masks[r]|=1<<x
            if last is not None and x==last[r]:sample_doubles[r]+=1
        last=d
    for r in range(n):
        assert sample_masks[r].bit_count()<=supports[r]
        assert fixers[r] or sample_doubles[r]==0
    return dict(bank=bank['id'],support=supports,fixing_letters=fixers,injective=injective,sample_support=[m.bit_count() for m in sample_masks],sample_doubles=sample_doubles,passing_slots=[r for r in range(n) if supports[r]==n and not fixers[r]])

def tiny_controls():
    rng=random.Random(240124);rows=[];cases=0
    for b in range(8):
        n=3;A='ABC';qs=[]
        for _ in A:
            q=list(range(n));rng.shuffle(q);qs.append(bytes(q))
        bank=dict(chars=A,qs=tuple(qs));deck=bytes(range(n))
        for r,timing in itertools.product(range(n),['before','after']):
            lookup=bank_groups(bank,r)
            all_words=[''.join(w) for w in itertools.product(A,repeat=4)]
            enc={w:encrypt_prefix(bank,deck,w,r,timing) for w in all_words}
            for target in itertools.product(range(n),repeat=4):
                result=decode_core(inverse(deck)[:n],target,lookup,A,r,timing,seconds=1)
                best=0
                for m in range(1,5):
                    if any(tuple(c[:m])==target[:m] for c in enc.values()):best=m
                    else:break
                assert result['matched']==best,(b,r,timing,target,result,best)
                depth=max(0,best-1) if timing=='before' else best
                possible=set(w[:depth] for w,c in enc.items() if tuple(c[:best])==target[:best])
                want=len(possible)*(len(A) if timing=='before' and best==4 else 1)
                assert result['count']==want,(result,want)
                assert result['status']!='UNKNOWN_CAP'
                cases+=1
            # Full permutation-state enumeration validates orbit and doubles with no probabilistic inference.
            reachable={deck};pending=[deck];seen_labels=set();double=False
            while pending:
                d=pending.pop()
                for q in qs:
                    nd=compose(d,q);seen_labels.add(d[r] if timing=='before' else nd[r])
                    double|=d[r]==nd[r]
                    if nd not in reachable:reachable.add(nd);pending.append(nd)
            orbit={r}
            while True:
                new=orbit|{q[x] for q in qs for x in orbit}
                if new==orbit:break
                orbit=new
            assert len(seen_labels)==len(orbit)
            assert double==any(q[r]==r for q in qs)
        rows.append(dict(bank=b,qs=[list(q) for q in qs]))
    return dict(exhaustive_decoder_cases=cases,toy_banks=rows)

def prepare():
    end=time.perf_counter()+300;guard(end)
    assert all(len(a)==26 and set(a)==set(AZ) for a in ALTARS)
    assert len(EN_NAMES)==26 and len(FI_NAMES)==29
    assert shuffle(range(83),'in42')==[v for i in range(41) for v in (42+i,i)]+[41]
    assert shuffle(range(83),'out42')==[42*j%83 for j in range(83)]
    assert shuffle(range(83),'in41')==[42*(j-1)%83 for j in range(83)]
    assert shuffle(range(8),'monge_over')==[7,5,3,1,0,2,4,6]
    assert shuffle(range(8),'monge_under')==[6,4,2,0,1,3,5,7]
    assert shuffle(range(8),'milk')==[3,4,2,5,1,6,0,7]
    assert shuffle(range(8),'down_under_stack')==[7,3,5,1,6,4,2,0]
    banks,aliases,decks,raw=material();guard(end)
    save('PROTOCOL.json',dict(created_utc=utc(),start_utc=START,hard_deadline_utc=datetime.fromtimestamp(DEADLINE,timezone.utc).isoformat(),source_sha256=sha(Path(__file__).read_bytes()),input=dict(path=INPUT,sha256=INPUT_SHA,exposure='All nine historically exposed; not a new holdout'),alphabets=ALPHABETS,altar_orders=ALTARS,letter_names=dict(english=EN_NAMES,finnish=FI_NAMES,space=dict(english='SPACE',finnish='VÄLILYÖNTI')),maps={a:[dict(name=n,values=v) for n,v in maps(A)] for a,A in ALPHABETS.items()},shuffles=SHUFFLES,recipes=RECIPES,decks=[dict(name=n,values=list(d)) for n,d in decks],slots=list(range(83)),timings=['before','after'],frames=['c0_metadata','c0_initial_left_cut'],raw_banks=raw,effective_banks=len(banks),historical_repeat_skip='Skip ascending / read0 / after / c0-initial-left-cut with nonzero dense positive alphabet steps; exactly the older dictionary cyclic GAK numericmix key S gives identity card book. Old key S is present; EN27 and FI30 each one effective configuration.',nominal_configurations=raw*len(decks)*83*4,effective_configurations=len(banks)*len(decks)*83*4,structural_rule='Support is the read-slot orbit under all letter permutations; no adjacent repeats for arbitrary text iff no action fixes read slot. A property of each action bank/read slot, independent of label permutation and before/after timing.',synthetic='512 fixed-seed letter actions per bank, observing all83 slots; exact finite orbit and fixed-site checks supply guarantees. Every deck/timing/frame inherits by permutation relabeling.',decode='Exhaust all fitting letters and distinct deck states; merge identical states with exact path counts, common forced prefix and lexicographically first representative. Never choose a letter to continue through a failed observation. Before-read is one observation delayed and final letter is unobserved.',ranking='Configurations: sum inferred letters over nine messages descending, then longest single-message prefix descending, then mean fixed EN/FI gram score of lexicographic witnesses descending, then ID. Also retain top50 individual longest outputs. Score is for representative display only, not global language optimization over ambiguous texts.',EN_grams=EN_GRAMS,FI_grams=FI_GRAMS,controls_timeout_seconds=300,run_timeout_seconds=2700,bank_timeout_seconds=60,message_timeout_seconds=.25,frontier_cap=10000,node_cap=100000,gate='No unknown-key fit, original-key gate change or gate credit. All valid prefixes re-encrypt; a substantive readable all-message result would require further independent verification.',owned_paths=['scripts/magician_procedures_20261024.py','notes/MAGICIAN_PROCEDURES_20261024.md','results/magician_procedures_20261024/','notes/IDEAS.md','README.md','AGENTS.md'],protected='No private fixture or historical truth input, broad raw/results/scratch search, game process, login, downloads, contact or external post.'))
    save('generated/BANKS.json',dict(banks=[{k:v for k,v in b.items() if k!='qs'} for b in banks],aliases=aliases))
    checks=tiny_controls();guard(end)
    oracle=0
    for b in banks:
        guard(end)
        for ch,k,q in zip(b['chars'],b['k'],b['qs']):
            assert sorted(q)==list(range(83))
            # Independent scatter positions reconstruct the physical full-deck result.
            original=list(range(83));random.Random(2402).shuffle(original)
            expected=operation(original,b['recipe'],k)
            inv=inverse(q);positions=inverse(bytes(original))[:83].translate(inv)
            got=[None]*83
            for label,pos in enumerate(positions):got[pos]=label
            assert got==expected
            oracle+=1
    roundtrips=0
    for b in banks:
        guard(end)
        r=max(range(83),key=lambda r:len({q[r] for q in b['qs']}))
        text='THE EYES';deck=decks[(roundtrips//2)%len(decks)][1]
        for timing in ['after','before']:
            wire=encrypt_prefix(b,deck,text,r,timing)
            got=decode_core(inverse(deck)[:83],wire,bank_groups(b,r),b['chars'],r,timing,seconds=1)
            assert got['status']=='COMPLETE',(b['id'],timing,got)
            assert encrypt_prefix(b,deck,got['text'],r,timing)==wire
            if len({q[r] for q in b['qs']})==len(b['chars']) and timing=='after':assert got['unique'] and got['text']==text
            roundtrips+=1
    structural_rows=[]
    for b in banks:guard(end);structural_rows.append(structural(b))
    save('generated/STRUCTURAL.json',dict(rows=structural_rows,bank_slot_pairs=len(banks)*83,passing_bank_slot_pairs=sum(len(s['passing_slots']) for s in structural_rows)))
    with (OUT/'STRUCTURAL.csv').open('x',encoding='utf8',newline='') as sf:
        sw=csv.writer(sf);sw.writerow(['bank','alphabet','recipe','map','reachable83_slots','no_double_slots','passing_slots','injective_slots'])
        for b,s in zip(banks,structural_rows):sw.writerow([b['id'],b['alphabet'],b['recipe'],b['map'],sum(x==83 for x in s['support']),sum(not x for x in s['fixing_letters']),'/'.join(map(str,s['passing_slots'])),sum(s['injective'])])
    save('CONTROLS.json',dict(completed_utc=utc(),actual_input_reads=0,permutation_scatter_oracles=oracle,synthetic_roundtrips=roundtrips,published_small_vectors=4,odd83_formula_vectors=3,**checks))
    print(wire_json(dict(stage='prepared',banks=len(banks),raw_banks=raw,configurations=len(banks)*len(decks)*83*4,passing_slots=sum(len(s['passing_slots']) for s in structural_rows))),flush=True)

def run_actual():
    end=time.perf_counter()+2700;guard(end);protocol=load('PROTOCOL.json');control=load('CONTROLS.json')
    assert control['actual_input_reads']==0
    assert protocol['source_sha256']==sha(Path(__file__).read_bytes())
    banks,aliases,decks,raw=material();structs={r['bank']:r for r in load('generated/STRUCTURAL.json')['rows']}
    rawinput=(ROOT/INPUT).read_bytes();assert sha(rawinput)==INPUT_SHA
    data=json.loads(rawinput)['messages'];messages={n:data[n]['values'] for n in NAMES}
    assert [len(messages[n])-1 for n in NAMES]==[98,102,117,101,136,123,118,119,113]
    assert set(itertools.chain.from_iterable(messages.values()))==set(range(83))
    save('STARTED.json',dict(utc=utc(),input_sha256=sha(rawinput),bytes=len(rawinput),command='python -X utf8 scripts/magician_procedures_20261024.py run'))
    totals=collections.Counter();byrecipe={};bybank=[];top=[];topindividual=[];complete=[];cid=0
    def rank(row):return (row['decoded_sum'],row['longest'],row['language_score'],-row['id'])
    def retain(container,item,key,limit=50):
        container.append(item);container.sort(key=key,reverse=True)
        if len(container)>limit:container.pop()
    with gzip.open(GEN/'TRIALS.csv.gz','xt',encoding='utf8',newline='',compresslevel=1) as f:
        writer=csv.writer(f);writer.writerow(['config','bank','deck','slot','timing','frame','predicate_pass','decoded_sum','longest','complete_messages','unique_messages','capped_messages','decoded_by_message','matched_by_message','path_counts_by_message'])
        for b in banks:
            guard(end);bank_end=time.perf_counter()+60;stats=collections.Counter();s=structs[b['id']];b['_bychar']=dict(zip(b['chars'],b['qs']));dense=b['qs']==tuple(bytes(list(range(83))[j+1:]+list(range(83))[:j+1]) for j in range(len(b['chars'])))
            for r,timing in itertools.product(range(83),['after','before']):
                lookup=bank_groups(b,r)
                for deckname,d in decks:
                    for frame in ['c0_metadata','c0_initial_left_cut']:
                        guard(end);guard(bank_end)
                        if dense and deckname=='ascending' and r==0 and timing=='after' and frame=='c0_initial_left_cut':
                            stats['historical_exact_repeats_skipped']+=1;continue
                        cid+=1;rows=[]
                        for name,whole in messages.items():
                            deck=d if frame=='c0_metadata' else d[whole[0]:]+d[:whole[0]]
                            initial=inverse(deck)[:83]
                            v=decode_core(initial,whole[1:],lookup,b['chars'],r,timing)
                            text=v['text'];replay_text=text[:-1] if timing=='before' and v['status']=='COMPLETE' else text
                            # Empty failed-before reads have no observed state to certify.
                            if v['matched']:
                                replay=encrypt_prefix(b,deck,replay_text,r,timing,include_next=timing=='before')
                                assert replay==whole[1:1+v['matched']]
                            v.update(message=name,language_score=score(text),replay=True)
                            rows.append(v)
                            stats['message_trials']+=1;stats['matched_outputs']+=v['matched'];stats['decoded_letters']+=v['decoded'];stats['complete_messages']+=v['status']=='COMPLETE';stats['capped_messages']+=v['status']=='UNKNOWN_CAP'
                            stats['unique_prefixes']+=v['unique'];stats['ambiguous_prefixes']+=not v['unique']
                            stats['max_decoded']=max(stats['max_decoded'],v['decoded'])
                        passed=r in s['passing_slots']
                        row=dict(id=cid,bank=b['id'],deck=deckname,slot=r,timing=timing,frame=frame,predicate_pass=passed,decoded_sum=sum(v['decoded'] for v in rows),longest=max(v['decoded'] for v in rows),language_score=round(sum(v['language_score'] for v in rows)/9,8),messages=rows)
                        stats['configurations']+=1;stats['predicate_passing_configurations']+=passed
                        stats['all_nine_complete']+=all(v['status']=='COMPLETE' for v in rows)
                        writer.writerow([cid,b['id'],deckname,r,timing,frame,int(passed),row['decoded_sum'],row['longest'],sum(v['status']=='COMPLETE' for v in rows),sum(v['unique'] for v in rows),sum(v['status']=='UNKNOWN_CAP' for v in rows),'/'.join(str(v['decoded']) for v in rows),'/'.join(str(v['matched']) for v in rows),'/'.join(str(v['count']) for v in rows)])
                        if not top or len(top)<50 or rank(row)>rank(top[-1]):retain(top,row,rank)
                        for v in rows:
                            if len(topindividual)>=50 and v['decoded']<topindividual[-1]['decoded']:continue
                            ir=dict(config=cid,bank=b['id'],deck=deckname,slot=r,timing=timing,frame=frame,predicate_pass=passed,**v)
                            ik=lambda x:(x['decoded'],x['language_score'],-x['config'],x['message'])
                            if not topindividual or len(topindividual)<50 or ik(ir)>ik(topindividual[-1]):retain(topindividual,ir,ik)
                        if any(v['status']=='COMPLETE' for v in rows):complete.append(row)
            bybank.append(dict(bank=b['id'],recipe=b['recipe'],map=b['map'],alphabet=b['alphabet'],seconds=round(60-(bank_end-time.perf_counter()),3),**stats))
            for k,v in stats.items():
                if k=='max_decoded':totals[k]=max(totals[k],v)
                else:totals[k]+=v
            print(wire_json(dict(bank=b['id'],done_banks=len(bybank),banks=len(banks),configurations=totals['configurations'],max_decoded=totals['max_decoded'],complete=totals['complete_messages'],capped=totals['capped_messages'])),flush=True)
    with (OUT/'BANK_RESULTS.csv').open('x',encoding='utf8',newline='') as bf:
        bw=csv.DictWriter(bf,fieldnames=sorted(set().union(*(r.keys() for r in bybank))));bw.writeheader();bw.writerows(bybank)
    save('SUMMARY.json',dict(completed_utc=utc(),status='COMPLETE',raw_banks=raw,effective_banks=len(banks),nominal_configurations=protocol['nominal_configurations'],exact_alias_configurations=protocol['nominal_configurations']-cid,totals=dict(totals),by_bank_file='BANK_RESULTS.csv',ranking='See PROTOCOL.json',structural_passing_banks=sum(bool(s['passing_slots']) for s in structs.values()),historical_exact_repeats_executed=0,historical_exact_repeats_skipped=totals['historical_exact_repeats_skipped'],known_limit='Per-bank aliases are skipped before Eye decoding. No historical unknown-key solver or literal menu is restarted.'))
    save('generated/TOP50_CONFIGS.json',top);save('generated/TOP50_OUTPUTS.json',topindividual);save('generated/COMPLETE.json',complete)
    save('TOP50_COMPACT.json',dict(configurations=[{k:v for k,v in r.items() if k!='messages'} for r in top],outputs=[{k:v for k,v in r.items() if k not in ('text','forced')} for r in topindividual]))
    print(wire_json(dict(stage='complete',**totals)),flush=True)

def inspect():
    top=load('generated/TOP50_CONFIGS.json');individual=load('generated/TOP50_OUTPUTS.json');banks={b['id']:b for b in load('generated/BANKS.json')['banks']}
    lines=[]
    for rank,c in enumerate(top,1):
        b=banks[c['bank']];lines.append(f"CONFIG {rank}: {c['id']} {b['recipe']} {b['map']} {b['alphabet']} {c['deck']} read{c['slot']} {c['timing']} {c['frame']} structural={c['predicate_pass']} sum={c['decoded_sum']}")
        for m in c['messages']:lines.append(f"  {m['message']} inferred={m['decoded']} matched={m['matched']} paths={m['count']} {m['status']} forced={m['forced']!r} witness={m['text']!r}")
    lines.append('INDIVIDUAL TOP 50')
    for rank,m in enumerate(individual,1):
        b=banks[m['bank']];lines.append(f"OUTPUT {rank}: config{m['config']} {m['message']} {b['recipe']} {b['map']} inferred={m['decoded']} matched={m['matched']} paths={m['count']} {m['status']} forced={m['forced']!r} witness={m['text']!r}")
    p=GEN/'READING.txt'
    with p.open('x',encoding='utf8',newline='\n') as f:f.write('\n'.join(lines)+'\n')
    print('\n'.join(lines))

def manifest():
    files=[]
    for p in sorted(GEN.rglob('*')):
        if p.is_file():
            raw=p.read_bytes();files.append(dict(path=p.relative_to(ROOT).as_posix(),bytes=len(raw),sha256=sha(raw)))
    save('MANIFEST.json',dict(created_utc=utc(),python=sys.version,dependencies='Python3.12 standard library only',seed=2026102401,files=files,regeneration=['Use a fresh output directory or checkout; receipts use exclusive creation.','python -X utf8 scripts/magician_procedures_20261024.py prepare','python -X utf8 scripts/magician_procedures_20261024.py run','python -X utf8 scripts/magician_procedures_20261024.py inspect','python -X utf8 scripts/magician_procedures_20261024.py manifest'],note='Change the declared absolute date/deadline for a newly authorized reproduction; preserve this run unchanged. No downloads. Generated logs, detailed scalar trials and display witnesses remain ignored.'))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['prepare','run','inspect','manifest']);a=p.parse_args()
    {'prepare':prepare,'run':run_actual,'inspect':inspect,'manifest':manifest}[a.stage]()
