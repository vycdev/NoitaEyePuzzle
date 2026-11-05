"""Fresh puzzle plants with recorded plaintext provenance, independent of old screens."""
from rt1065_screen import *
import urllib.request,unicodedata
# This independent generator imposes the declared synthetic1054 geometry, not
# the literal18 Eye coordinates. No parameter or key redraw uses detector output.
COPIES=[(i,54+3*i,j,54+3*j,34) for i,j in itertools.combinations(range(3),2)]+[(i,50+2*(i-3),j,50+2*(j-3),34) for i,j in itertools.combinations(range(3,9),2)]
def opening(i,j):
    if j<3:return 24
    if i>=6:return 20
    if i in [4,6,7,8] and j in [4,6,7,8]:return 9
    if i>=3:return 5
    return 2
def lcp(a,b):return next((k for k,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
def plaintext(seed,corpus=None):
    rng=random.Random(seed);base=[sum(L[:i]) for i in range(9)];p=list(range(sum(L)))
    def root(x):
        while p[x]!=x:p[x]=p[p[x]];x=p[x]
        return x
    def join(x,y):p[root(y)]=root(x)
    for i,j in itertools.combinations(range(9),2):
        for k in range(opening(i,j)):join(base[i]+k,base[j]+k)
    for i,s,j,t,n in COPIES:
        for k in range(n):join(base[i]+s+k,base[j]+t+k)
    places=collections.defaultdict(list)
    for i,n in enumerate(L):
        for k in range(n):places[root(base[i]+k)].append((i,k))
    neq=collections.defaultdict(set)
    for i,j in itertools.combinations(range(9),2):
        k=opening(i,j);a,b=root(base[i]+k),root(base[j]+k);assert a!=b;neq[a].add(b);neq[b].add(a)
    value={};windows=[]
    for i,n in enumerate(L):
        k=0
        while k<n:
            r=root(base[i]+k)
            if r in value:k+=1;continue
            seq=[r]
            while k+len(seq)<n:
                nr=root(base[i]+k+len(seq))
                if nr in value or nr in seq or places[nr]!=[(j,t+len(seq)) for j,t in places[r]]:break
                seq.append(nr)
            for attempt in range(10000):
                offset=rng.randrange(len(corpus)-len(seq)+1) if corpus else None
                vals=[('abcdefghijklmnopqrstuvwxyz '.index(c)) for c in corpus[offset:offset+len(seq)]] if corpus else [rng.randrange(27) for _ in seq]
                proposal=value|dict(zip(seq,vals))
                if all(proposal[a]!=proposal[b] for a in seq for b in neq[a] if b in proposal):break
            else:raise RuntimeError('source fork generation cap')
            value.update(zip(seq,vals));windows.append(dict(body=i,start=k,length=len(seq),offset=offset));k+=len(seq)
    text=[[value[root(base[i]+k)] for k in range(n)] for i,n in enumerate(L)]
    assert all(lcp(text[i],text[j])==opening(i,j) for i,j in itertools.combinations(range(9),2))
    assert all(text[i][s:s+n]==text[j][t:t+n] for i,s,j,t,n in COPIES)
    return text,windows

def machine(kind,seed):
    rng=random.Random(seed)
    if kind=='AFFINE83':
        actions=[[(pow(2,(a+1)%82,83)*x+a*a+1)%83 for x in range(83)] for a in range(27)];bank=[3*a for a in range(27)]
    elif kind=='DIHEDRAL83':
        actions=[[(((-1 if a%2 else 1)*x)+a+1)%83 for x in range(83)] for a in range(27)];bank=[3*a for a in range(27)]
    elif kind=='BLOCK3':
        actions=[]
        for a in range(27):
            blocks=list(range(27));rng.shuffle(blocks);q=[]
            for b in range(27):
                inside=list(range(3));rng.shuffle(inside);q.extend(3*blocks[b]+x for x in inside)
            actions.append(q+[81,82])
        bank=list(range(25))+[81,82]
    else:
        version=int(kind[-1]);a0,b0=[(0,1),(0,7),(2,19)][version]
        actions=[]
        for a in range(27):
            t=list(range(83))
            if a and (a+version)%3!=0:
                x,y=(a0+a*version)%83,(b0+a*version)%83;t[x],t[y]=t[y],t[x]
            actions.append([t[(x+1)%83] for x in range(83)])
        # U0=C and some U_a*C^-1 is a transposition. The cyclic translates
        # of its edge form a connected graph on prime83 sites: generated S83.
        bank=[3*a for a in range(27)]
    label=list(range(83));rng.shuffle(label)
    return actions,bank,label

def encode(actions,bank,reset,text):
    cipher=[];states=[]
    for row in text:
        deck=list(reset);out=[];trace=[]
        for a in row:
            trace.append(list(deck));out.append(deck[bank[a]]);deck=[deck[x] for x in actions[a]]
        cipher.append(out);states.append(trace)
    return cipher,states

def true_hits(hits,text):return [h for h in hits if text[h['i']][h['s']:h['t']]==text[h['j']][h['u']:h['v']]]
def membership(f,kind,reset):
    inv={x:i for i,x in enumerate(reset)};g={inv[a]:inv[b] for a,b in f.items()}
    if kind=='AFFINE83':
        return any(all((a*x+b)%83==y for x,y in g.items()) for a in range(1,83) for b in range(83))
    if kind=='DIHEDRAL83':return any(all((sign*x+b)%83==y for x,y in g.items()) for sign in [1,-1] for b in range(83))
    if kind=='BLOCK3':
        if any((x>=81 or y>=81) and x!=y for x,y in g.items()):return False
        return all((a//3==b//3)==(g[a]//3==g[b]//3) for a,b in itertools.combinations([x for x in g if x<81],2))
    return True

def control_run():
    clock('stage1_controls_start');rows=[]
    for k,kind in enumerate(['AFFINE83','DIHEDRAL83','BLOCK3','S83_0','S83_1','S83_2']):
        seed=1065000000+k;text,windows=plaintext(seed);actions,bank,reset=machine(kind,seed+100)
        cipher,states=encode(actions,bank,reset,text);hits=independent_detect(cipher);assert hits==frozen_detect(cipher)
        true=true_hits(hits,text);false=[h for h in hits if h not in true]
        # A full relative state is an independent ground-truth group witness
        # for every genuine detected copy, with exact output replay.
        for h in true:
            a=states[h['i']][h['s']];b=states[h['j']][h['u']];relative=dict(zip(a,b));assert all(relative[x]==y for x,y in h['arrows'])
            assert membership(dict(h['arrows']),kind,reset)
        whole=predicates(hits);truth=predicates(true)
        expected={'AFFINE83':['AQ82','DUMMY'],'DIHEDRAL83':['DTRI','AQ82'],'BLOCK3':['SD_TRIPLE']}.get(kind,[])
        expected=[x for x in expected if x!='DUMMY']
        false_refuted=[m for m in expected if whole[m]['refuted']]
        truth_false_refuted=[m for m in expected if truth[m]['refuted']]
        wrong_refuted=[m for m in ['AQ82','DTRI','SD_TRIPLE','WALL9'] if whole[m]['refuted']] if kind.startswith('S83') else []
        # Test the actual known block labelling as an exact positive witness,
        # rather than forcing a synthetic subset to occupy all81 active labels.
        true_group_all_pass=all(membership(dict(h['arrows']),kind,reset) for h in true)
        row=dict(kind=kind,seed=seed,detected=len(hits),true_windows=len(true),false_windows=len(false),true_group_all_pass=true_group_all_pass,all_detected_group_members=sum(membership(dict(h['arrows']),kind,reset) for h in hits),false_refuted_machine=false_refuted,true_only_false_refuted=truth_false_refuted,wrong_group_refutations=wrong_refuted,all_output={m:thin_result(r) for m,r in whole.items()},true_only={m:thin_result(r) for m,r in truth.items()},packet=pin_save(f'controls/{kind}.json',dict(ciphertext=cipher,plaintext=text,actions=actions,bank=bank,reset=reset,detected=hits,windows=windows)),false_coordinates=[{q:h[q] for q in ['i','j','s','t','u','v']} for h in false])
        rows.append(row);print('control',kind,'windows',len(hits),'false',len(false),'false_refuted',false_refuted,flush=True)
    false_positive=[dict(kind=r['kind'],machines=r['false_refuted_machine']) for r in rows if r['false_refuted_machine']]
    write(R/'INVARIANT_CONTROLS1065.json',dict(cases=rows,screen_unsound=bool(false_positive),false_positive_controls=false_positive,true_only_checks_pass=all(not r['true_only_false_refuted'] and r['true_group_all_pass'] for r in rows),s83_negative_controls_pass=all(r['wrong_group_refutations'] for r in rows if r['kind'].startswith('S83')),caveat='A true model plus accidental detector window is a counterexample to unconditional screen use. Conditional copy group proof remains valid. Control source is uniform A27 with prescribed geometry; natural-prose detector rates are reported separately.'))
    clock('stage1_controls_checkpoint',cases=len(rows),false_positive_controls=false_positive)
def thin_result(r):
    z=dict(r);z.pop('component',None)
    if z.get('certificate'):
        z['certificate']=dict(z['certificate']);z['certificate'].pop('arrows',None)
    return z
def pin_save(name,obj):
    p=G/name;write(p,obj);return pin(p)

def books():
    for bid in [63000,63001]:
        p=G/f'books/pg{bid}.txt';p.parent.mkdir(parents=True,exist_ok=True)
        if not p.exists():
            with urllib.request.urlopen(f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt',timeout=40) as f:p.write_bytes(f.read())
        raw=p.read_bytes();s=raw.decode('utf-8-sig');s=re.split(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*?\*\*\*',s,flags=re.I|re.S)[-1];s=re.split(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK',s,flags=re.I)[0]
        s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower();s=' '.join(re.sub('[^a-z]+',' ',s).split());assert len(s)>10000
        norm=G/f'books/A27_{bid}.txt';norm.write_text(s+'\n');yield dict(book=bid,url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt',raw=pin(p),normalized=pin(norm),characters=len(s))
def rate_run():
    clock('stage2_detector_rate_start');source=list(books());write(R/'SOURCES1065.json',dict(books=source,purpose='detector calibration only; no recovery gates generated'))
    # Frozen1061 machine actions are permitted read-only for plant generation.
    # The screen, framing, detector and truth classifier import none of that code.
    from m82_1061_models import action as old_action
    write(R/'DETECTOR_FREEZE1065.json',dict(before_plants=True,seeds=[1065200000+i for i in range(8)],null_seeds=[1065210000+i for i in range(8)],sources=pin(R/'SOURCES1065.json'),generator=pin(pathlib.Path(__file__)),machines=['RAIL3','SD_SWAP'],law='Verbatim normalized windows with disclosed joins imposing36opening forks and18shifted34-character copies; no Eye49-cell mask conditioning. Four fresh plants per machine, no redraw. Matched nulls use independent uniform A27 text with the same opening tree and no imposed post-opening copies, then same machine/key and common random label permutation. Exact framing and no-double guaranteed. Not histogram-matched or an exchangeable significance null.',truth='A detected window is true iff the entire two plaintext slices are identical. Accidental compatible boundary extensions count false; also report overlap with imposed copies.'))
    rows=[]
    for k in range(8):
        kind=['RAIL3','SD_SWAP'][k//4];seed=1065200000+k;rng=random.Random(seed);key=[rng.randrange(27),rng.randrange(25 if kind=='RAIL3' else 27),rng.randrange(83)]
        text,windows=plaintext(seed,(G/f"books/A27_{source[k%2]['book']}.txt").read_text().strip())
        actions=[old_action(kind,key,a) for a in range(27)];reset=[(i+key[2])%83 for i in range(83)];cipher,states=encode(actions,[3*a for a in range(27)],reset,text)
        hits=independent_detect(cipher);assert hits==frozen_detect(cipher);true=true_hits(hits,text);false=[h for h in hits if h not in true]
        # Matched no-copy null: retain exact source opening tree only.
        null_rng=random.Random(1065210000+k);null=[[null_rng.randrange(27) for _ in range(n)] for n in L]
        for j in range(1,9):
            i=max(range(j),key=lambda i:opening(i,j));n=opening(i,j);null[j][:n]=null[i][:n]
            while any(null[j][opening(i,j)]==null[i][opening(i,j)] for i in range(j)):null[j][n]=null_rng.randrange(27)
        assert all(lcp(null[i],null[j])==opening(i,j) for i,j in itertools.combinations(range(9),2))
        nc,_=encode(actions,[3*a for a in range(27)],reset,null);pi=list(range(83));null_rng.shuffle(pi);nc=[[pi[x] for x in row] for row in nc]
        nh=independent_detect(nc);assert nh==frozen_detect(nc);nt=true_hits(nh,null)
        assert not any(a==b for packet in [cipher,nc] for row in packet for a,b in zip(row,row[1:]))
        row=dict(model=kind,seed=seed,key=key,book=source[k%2]['book'],detected=len(hits),false=len(false),true=len(true),null_detected=len(nh),null_false=len(nh)-len(nt),null_true=len(nt),false_coordinates=[{q:h[q] for q in ['i','j','s','t','u','v']} for h in false],input=pin_save(f'rate/plant_{k}.json',dict(ciphertext=cipher,plaintext=text,detected=hits,windows=windows)),null=pin_save(f'rate/null_{k}.json',dict(ciphertext=nc,plaintext=null,detected=nh)))
        rows.append(row);print('rate',kind,k,'detected/false',len(hits),len(false),'null',len(nh),flush=True)
    den=sum(r['detected'] for r in rows);num=sum(r['false'] for r in rows);nd=sum(r['null_detected'] for r in rows);nf=sum(r['null_false'] for r in rows)
    write(R/'DETECTOR_RATE1065.json',dict(rows=rows,plants=dict(packets=8,detected=den,false_windows=num,false_window_rate=num/den if den else None,packets_with_false=sum(r['false']>0 for r in rows)),nulls=dict(packets=8,detected=nd,false_windows=nf,false_window_rate=nf/nd if nd else None,packets_with_false=sum(r['null_false']>0 for r in rows)),limitations='Conditional on two books, joined source geometry, eight independent keys and declared null law. Windows within a packet overlap and are not independent. This rate is not a posterior probability that a particular Eye passage is false. RAIL3 actually generates A83, not S83; SD_SWAP generates S83.'))
    clock('stage2_detector_checkpoint',detected=den,false=num,null_detected=nd,null_false=nf)
if __name__=='__main__':
    if sys.argv[1]=='controls':control_run()
    elif sys.argv[1]=='rate':rate_run()
