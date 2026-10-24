"""Literal binary-faro and classic-principle screen. No fitted keys. Python stdlib."""
from __future__ import annotations
import magician_procedures_20261024 as old
from magician_procedures_20261024 import *
import inspect
OUT=ROOT/'results/elmsley_and_classic_20261024';GEN=OUT/'generated'
START='2026-10-24T15:25:16Z'
DEADLINE=datetime(2026,10,24,18,25,16,tzinfo=timezone.utc).timestamp()
old.OUT=OUT;old.GEN=GEN;old.DEADLINE=DEADLINE
CONVENTIONS=['top42','bottom42','fixed0','fixed41','fixed82']
WRAPPERS=['fixed','power','cut_then','then_cut','conjugate','opposite_conjugate']
RECIPES=([f'binary/{c}/{o}/{z}/{d}' for c,o,z,d in itertools.product(CONVENTIONS,['msb','lsb'],['minimal','zero_empty','seven'],['send','inverse'])]
 +[f'return/{c}/{tie}' for c,tie in itertools.product(CONVENTIONS,['OI','IO'])]
 +[f'stay/{f}/{s}' for f,s in itertools.product([0,41,82],['in','out'])]
 +[f'gil/{split}/{half}/{start}/{w}' for split,half,start,w in itertools.product([41,42],['top','bottom'],['top','bottom'],WRAPPERS)]
 +['cato/cut_flip','cato/flip_cut','hummer/cut_flip','hummer/flip_cut'])

def maps(A):return [(n,k) for n,k in old.maps(A) if 'name_length' not in n]
def cut(d,k):k%=len(d);return d[k:]+d[:k]
def unsigned_inverse(q):return old.inverse(bytes(q))[:len(q)]

def faro(d,conv,inside):
    if conv.startswith('fixed'):
        f=int(conv[5:]);held=d[f];active=d[:f]+d[f+1:]
        result=faro(active,'even',inside);return result[:f]+[held]+result[f:]
    n=len(d);m=(n+1)//2 if conv=='top42' else n//2
    a,b=d[:m],d[m:];first,second=(b,a) if inside else (a,b)
    result=[]
    for j in range(max(len(a),len(b))):
        if j<len(first):result.append(first[j])
        if j<len(second):result.append(second[j])
    return result

@functools.lru_cache(None)
def faro_q(conv,inside):return bytes(faro(list(range(83)),conv,inside))

def bits(k,order,zero):
    word=format(k,'07b') if zero=='seven' else ('' if k==0 and zero=='zero_empty' else bin(k)[2:])
    return word if order=='msb' else word[::-1]

@functools.lru_cache(None)
def return_word(conv,k,tie):
    # Forward-only shortest public position path, ties fixed before Eye access.
    moves={s:unsigned_inverse(faro_q(conv,s=='I')) for s in 'OI'}
    todo=collections.deque([(k,'')]);seen={k}
    while todo:
        p,w=todo.popleft()
        if p==0:return w
        for s in tie:
            p2=moves[s][p]
            if p2 not in seen:seen.add(p2);todo.append((p2,w+s))
    return None

def gil(d,split,half,start):
    a,b=d[:split],d[split:]
    if half=='top':a=a[::-1]
    else:b=b[::-1]
    first,second=(a,b) if start=='top' else (b,a)
    ans=[]
    for j in range(max(len(a),len(b))):
        if j<len(first):ans.append(first[j])
        if j<len(second):ans.append(second[j])
    return ans

def operation(deck,recipe,k):
    d=list(deck);parts=recipe.split('/');family=parts[0]
    if family=='binary':
        _,conv,order,zero,direction=parts
        q=bytes(range(83))
        for bit in bits(k,order,zero):q=compose(q,faro_q(conv,bit=='1'))
        if direction=='inverse':q=unsigned_inverse(q)
        return [d[i] for i in q]
    if family=='return':
        _,conv,tie=parts;w=return_word(conv,k,tie)
        if w is None:raise ValueError('No forward path from k to top under this fixed-card convention')
        for s in w:d=faro(d,conv,s=='I')
        return d
    if family=='stay':
        _,f,s=parts;q=faro_q('fixed'+f,s=='in')
        return [d[i] for i in power(q,k)]
    if family=='gil':
        _,split,half,start,w=parts;split=int(split)
        q=bytes(gil(list(range(83)),split,half,start))
        if w=='fixed':return [d[i] for i in q]
        if w=='power':return [d[i] for i in power(q,k)]
        if w=='cut_then':return gil(cut(d,k),split,half,start)
        if w=='then_cut':return cut(gil(d,split,half,start),k)
        if w=='conjugate':return cut(gil(cut(d,-k),split,half,start),k)
        return cut(gil(cut(d,k),split,half,start),-k)
    if family in ['cato','hummer']:
        def flip(a):return a[:2][::-1]+a[2:] if family=='cato' else a[:-2]+a[-2:][::-1]
        return flip(cut(d,k)) if parts[1]=='cut_flip' else cut(flip(d),k)
    raise ValueError(recipe)

@functools.lru_cache(1)
def material():
    guard();identity=bytes(range(83));banks=[];aliases=[];seen={};unsupported=[];prior=[]
    historical,_,decks,_=old.material()
    historical_sigs={(b['chars'],tuple(b['qs'])):b['id'] for b in historical}
    perms={}
    for recipe in RECIPES:
        guard();perms[recipe]={}
        for k in range(83):
            try:perms[recipe][k]=bytes(operation(identity,recipe,k))
            except ValueError:perms[recipe][k]=None
    raw=0
    for an,A in ALPHABETS.items():
        for mn,ks in maps(A):
            for recipe in RECIPES:
                raw+=1;qs=tuple(perms[recipe][k] for k in ks)
                decl=dict(alphabet=an,map=mn,recipe=recipe)
                if None in qs:unsupported.append(dict(**decl,unreachable_numbers=sorted({k for k,q in zip(ks,qs) if q is None})));continue
                sig=(A,qs)
                if sig in historical_sigs:prior.append(dict(**decl,prior_bank=historical_sigs[sig]));continue
                if sig not in seen:
                    bid=f'E{len(banks)+1:04d}';seen[sig]=bid
                    banks.append(dict(id=bid,alphabet=an,chars=A,recipe=recipe,map=mn,k=ks,qs=qs))
                aliases.append(dict(**decl,bank=seen[sig]))
    material.audit=dict(raw_declarations=raw,unsupported=unsupported,historical_exact_bank_skips=prior,within_menu_aliases=len(aliases)-len(banks))
    return banks,aliases,decks,raw

# Independent physical implementation: signed cards retain their own orientation.
def physical(deck,recipe,k):
    d=list(deck);parts=recipe.split('/');family=parts[0]
    def rotate(a,n):
        z=collections.deque(a);z.rotate(-n);return list(z)
    def flip(a):return [(c,1-face) for c,face in reversed(a)]
    def riffle(a,b,start):
        a=collections.deque(a);b=collections.deque(b);ans=[];side=start
        while a and b:
            ans.append((a if side==0 else b).popleft());side=1-side
        return ans+list(a)+list(b)
    def f(a,conv,inside):
        if conv.startswith('fixed'):
            ix=int(conv[5:]);card=a.pop(ix);v=f(a,'even',inside);v.insert(ix,card);return v
        m=42 if conv=='top42' else len(a)//2
        return riffle(a[:m],a[m:],1 if inside else 0)
    if family=='binary':
        _,conv,order,zero,direction=parts
        word=bits(k,order,zero)
        if direction=='send':
            for s in word:d=f(d,conv,s=='1')
        else:
            for s in reversed(word):
                positions=f([(j,0) for j in range(83)],conv,s=='1');nd=[None]*83
                for j,(p,_) in enumerate(positions):nd[p]=d[j]
                d=nd
        return d
    if family=='return':
        _,conv,tie=parts
        # Independent path construction by reverse distances from position zero.
        gs={s:[c for c,_ in f([(j,0) for j in range(83)],conv,s=='I')] for s in 'OI'}
        dist={0:0};todo=collections.deque([0])
        while todo:
            p=todo.popleft()
            for s in tie:
                prev=gs[s][p]
                if prev not in dist:dist[prev]=dist[p]+1;todo.append(prev)
        if k not in dist:raise ValueError('unreachable')
        p=k
        while p:
            for s in tie:
                p2=gs[s].index(p)
                if dist.get(p2)==dist[p]-1:d=f(d,conv,s=='I');p=p2;break
            else:raise AssertionError('no descending path')
        return d
    if family=='stay':
        _,ix,s=parts
        for _ in range(k):d=f(d,'fixed'+ix,s=='in')
        return d
    if family=='gil':
        _,m,h,s,w=parts;m=int(m)
        def g(a):
            left,right=a[:m],a[m:]
            if h=='top':left=left[::-1]
            else:right=right[::-1]
            return riffle(left,right,0 if s=='top' else 1)
        if w=='fixed':return g(d)
        if w=='power':
            for _ in range(k):d=g(d)
            return d
        if w=='cut_then':return g(rotate(d,k))
        if w=='then_cut':return rotate(g(d),k)
        if w=='conjugate':return rotate(g(rotate(d,-k)),k)
        return rotate(g(rotate(d,k)),-k)
    def turn(a):return flip(a[:2])+a[2:] if family=='cato' else a[:-2]+flip(a[-2:])
    return turn(rotate(d,k)) if parts[1]=='cut_flip' else rotate(turn(d),k)

def prepare():
    end=time.perf_counter()+600;guard(end)
    banks,aliases,decks,raw=material();audit=material.audit
    save('OVERLAP.json',dict(created_utc=utc(),**audit,skipped_down_under='All four complete collecting conventions power:k were already in the magician screen. No Australian/down-under/under-down repeat is run.',stay_stack='Even82 complementary-pair faros with a fixed card are new; binary stay-stack sequences are exact aliases of fixed-position binary actions, not separate executions.',prior_faro='Prior swap/read-variable-position and fitted cut-conjugate models are not restarted. Exact alphabet/action-bank matches against every prior magician bank are skipped.',held_read='Holding the observed card out at its read slot fixes that identity throughout every action, so support=1 and adjacent doubles are forced. All83 slots,18 decks,2 timings,2 frames fail both predicates. No pointless Eye decoder is executed.'))
    save('generated/BANKS.json',dict(banks=[{k:v for k,v in b.items() if k!='qs'} for b in banks],aliases=aliases))
    save('PROTOCOL.json',dict(created_utc=utc(),start_utc=START,hard_deadline_utc=datetime.fromtimestamp(DEADLINE,timezone.utc).isoformat(),source_sha256=sha(Path(__file__).read_bytes()),base_source_sha256=sha((ROOT/'scripts/magician_procedures_20261024.py').read_bytes()),input=dict(path=INPUT,sha256=INPUT_SHA,exposure='All nine already exposed; no holdout'),alphabets=ALPHABETS,maps={a:[dict(name=n,values=k) for n,k in maps(A)] for a,A in ALPHABETS.items()},recipes=RECIPES,decks=[dict(name=n,values=list(d)) for n,d in decks],slots=list(range(83)),timings=['after','before'],frames=['c0_metadata','c0_initial_left_cut'],raw_banks=raw,effective_banks=len(banks),nominal_configurations=raw*len(decks)*83*4,effective_configurations=len(banks)*len(decks)*83*4,conventions=CONVENTIONS,binary='Minimal unsigned binary includes a zero digit for k=0; zero_empty omits it; seven zero-pads to seven bits. MSB or LSB first. send follows each digit (1=in,0=out); inverse undoes the entire word in reverse order with actual inverse shuffles, not by exchanging in/out.',return_rule='Additional forward-only shortest sequence taking physical position k to0, BFS on83 public positions; ties O-before-I or I-before-O. Undefined maps are UNSUPPORTED, never patched.',fixed='Remove card at fixed positional coordinate0,41,82; faro remaining82 as41+41, reinsert at same coordinate after every elementary shuffle. Held-read convention fails analytically at every read slot.',orientation='CATO: cut k then flip top2 as packet, or flip top2 then cut k. Hummer requested bottom2 analogue, both orders. Every card owns a face bit; signed controls carry all83 bits. Identity-only read is an exact quotient: orientation never controls action/read, so no extra ciphertext bit or face-dependent label is invented.',gilbreath='Deterministic perfect alternating riffles only; top41/bottom42 or top42/bottom41; reverse top or bottom packet; start from top or bottom packet; append leftover. Six numeric wrappers as prior screen. Random/imperfect riffles are not exhaustively screened.',stay='Repeat k times an even82 in/out faro plus fixed0/41/82. Complementary pairs in active82 remain complementary; fixed41 gives physical j,82-j pairs plus centre singleton. Binary versions already counted under fixed-position actions.',structural_rule='Exact generated permutation orbit gives all83 support; no allowed letter action may fix the read slot for universal no adjacent doubles.512 fixed-seed synthetic actions inspect every slot. Same predicates for every literal deck/frame/timing.',decode='Exhaust all fitting letters and distinct deck states; merge exact path counts and forced prefix. Stop at first empty frontier; no repairs. Before-move reads infer one fewer letter. Ambiguous witnesses are diagnostics, not uniquely recovered text.',ranking='Sum inferred letters over nine messages descending; then mean frozen EN/FI gram score of canonical witnesses descending; then configuration ID ascending. Additional top50 individual prefixes by length then score. No longest-prefix tiebreak before language.',EN_grams=EN_GRAMS,FI_grams=FI_GRAMS,prepare_timeout_seconds=600,run_timeout_seconds=3300,bank_timeout_seconds=60,message_timeout_seconds=.25,frontier_cap=10000,node_cap=100000,owned_paths=['scripts/elmsley_and_classic_20261024.py','scripts/verify_elmsley_and_classic_20261024.py','results/elmsley_and_classic_20261024/','notes/ELMSLEY_AND_CLASSIC_PRINCIPLES_20261024.md','notes/IDEAS.md','README.md','AGENTS.md','data/research-map.json','research-map.html'],input_allowlist=[INPUT],gate='Zero unknown-key fitting; zero original-key gate credit or change. No private/truth input, game, login, login-dependent download, contact, post, stopped solver restart.'))
    checks=old.tiny_controls();guard(end);oracles=0;undefined=0
    signed=[(i,i%2) for i in range(83)];rng=random.Random(241025);rng.shuffle(signed)
    for recipe in RECIPES:
        for k in range(83):
            guard(end)
            try:q=operation(range(83),recipe,k)
            except ValueError:
                try:physical(signed,recipe,k)
                except ValueError:undefined+=1;continue
                raise AssertionError('physical path unexpectedly exists')
            assert sorted(q)==list(range(83));p=physical(signed,recipe,k)
            assert [c for c,face in p]==[signed[j][0] for j in q],(recipe,k)
            # Signs affect neither future unsigned permutations nor identity reads.
            assert sorted(c for c,face in p)==list(range(83));oracles+=1
    top_controls=0
    for k in range(83):
        q=operation(range(83),'binary/top42/msb/minimal/send',k);assert q.index(0)==k
        inv=operation(range(83),'binary/top42/msb/minimal/inverse',k);assert inv[0]==k
        top_controls+=2
    pair_controls=0
    for f in [0,41,82]:
        for inside in [False,True]:
            d=faro(list(range(83)),'fixed'+str(f),inside);a=d[:f]+d[f+1:];orig=[i for i in range(83) if i!=f]
            rank={c:i for i,c in enumerate(orig)}
            assert d[f]==f and all(rank[a[j]]+rank[a[81-j]]==81 for j in range(82));pair_controls+=1
    held_controls=0
    for r in range(83):
        for inside in [False,True]:assert faro(list(range(83)),'fixed'+str(r),inside)[r]==r;held_controls+=1
    rounds=0;structs=[]
    for b in banks:
        guard(end);r=max(range(83),key=lambda r:len({q[r] for q in b['qs']}));deck=decks[rounds%18][1]
        for timing in ['after','before']:
            text='THE EYES';wire=encrypt_prefix(b,deck,text,r,timing)
            got=decode_core(inverse(deck)[:83],wire,bank_groups(b,r),b['chars'],r,timing,seconds=1)
            assert got['status']=='COMPLETE' and encrypt_prefix(b,deck,got['text'],r,timing)==wire
            if timing=='after' and len({q[r] for q in b['qs']})==len(b['chars']):assert got['unique'] and got['text']==text
            rounds+=1
        structs.append(structural(b))
    save('generated/STRUCTURAL.json',dict(rows=structs,bank_slot_pairs=len(banks)*83,passing_bank_slot_pairs=sum(len(s['passing_slots']) for s in structs)))
    with (OUT/'STRUCTURAL.csv').open('x',encoding='utf8',newline='') as f:
        w=csv.writer(f);w.writerow(['bank','alphabet','recipe','map','reachable83_slots','no_double_slots','passing_slots','injective_slots'])
        for b,s in zip(banks,structs):w.writerow([b['id'],b['alphabet'],b['recipe'],b['map'],sum(x==83 for x in s['support']),sum(not x for x in s['fixing_letters']),'/'.join(map(str,s['passing_slots'])),sum(s['injective'])])
    save('CONTROLS.json',dict(completed_utc=utc(),actual_input_reads=0,independent_signed_physical_comparisons=oracles,independent_undefined_path_checks=undefined,elmsley_top_and_inverse_vectors=top_controls,stay_stack_pair_controls=pair_controls,held_read_fixed_controls=held_controls,synthetic_roundtrips=rounds,**checks))
    print(wire_json(dict(stage='prepared',banks=len(banks),raw_banks=raw,passing_bank_slots=sum(len(s['passing_slots']) for s in structs),audit={k:len(v) if isinstance(v,list) else v for k,v in audit.items()})),flush=True)

def run_actual():
    end=time.perf_counter()+3300;guard(end);protocol=load('PROTOCOL.json');control=load('CONTROLS.json')
    assert control['actual_input_reads']==0
    assert protocol['source_sha256']==sha(Path(__file__).read_bytes())
    banks,aliases,decks,raw=material();structs={r['bank']:r for r in load('generated/STRUCTURAL.json')['rows']}
    rawinput=(ROOT/INPUT).read_bytes();assert sha(rawinput)==INPUT_SHA
    data=json.loads(rawinput)['messages'];messages={n:data[n]['values'] for n in NAMES}
    assert [len(messages[n])-1 for n in NAMES]==[98,102,117,101,136,123,118,119,113]
    assert set(itertools.chain.from_iterable(messages.values()))==set(range(83))
    save('STARTED.json',dict(utc=utc(),input_sha256=sha(rawinput),bytes=len(rawinput),command='python -X utf8 scripts/elmsley_and_classic_20261024.py run'))
    totals=collections.Counter();byrecipe={};bybank=[];top=[];topindividual=[];complete=[];cid=0
    def rank(row):return (row['decoded_sum'],row['language_score'],-row['id'])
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


def manifest():
    files=[]
    for p in sorted(GEN.iterdir()):
        guard()
        if p.is_file():
            h=hashlib.sha256()
            with p.open('rb') as f:
                for chunk in iter(lambda:f.read(4*1024*1024),b''):h.update(chunk)
            files.append(dict(path=p.relative_to(ROOT).as_posix(),bytes=p.stat().st_size,sha256=h.hexdigest()))
    save('MANIFEST.json',dict(created_utc=utc(),python=sys.version,dependencies='Python3.12 stdlib only; imports preserved magician runner pure functions',files=files,commands=['python -X utf8 scripts/elmsley_and_classic_20261024.py prepare','python -X utf8 scripts/elmsley_and_classic_20261024.py run','python -X utf8 scripts/verify_elmsley_and_classic_20261024.py','python -X utf8 scripts/elmsley_and_classic_20261024.py manifest'],reproduction='Receipts exclusive-create; use a fresh owned directory and newly authorized absolute deadline. Never overwrite this run. Seed2026102401 structural; signed oracle shuffle241025.'))
if __name__=='__main__':
    if sys.platform=='win32':
        import ctypes
        assert ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['prepare','run','manifest']);a=p.parse_args();guard()
    {'prepare':prepare,'run':run_actual,'manifest':manifest}[a.stage]()
