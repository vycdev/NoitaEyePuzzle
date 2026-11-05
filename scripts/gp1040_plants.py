"""Verbatim natural forks first; at most one disclosed clause-start join/body."""
from gp1040_sources import *
def pool(books,a):
    rows=[];seen=set()
    for b in books:
        raw=(G/f'books/pg{b["book"]}.txt').read_text(encoding='utf-8-sig');lo=re.search(r'\*\*\* START OF .*?\*\*\*',raw).end();hi=re.search(r'\*\*\* END OF .*?\*\*\*',raw).start();body=raw[lo:hi]
        boundaries={}
        for match in re.finditer(r'[.!?;:,](?:["”’\x27)\]]*)\s+',body):
            before=body[max(0,match.start()-24):match.start()];word=re.search(r'([\w]+)$',before)
            if body[match.start()]=='.'and word and(word[1].lower()in{'mr','mrs','ms','dr','gen','col','lt','st','no','vol','fig','capt','prof','rev','esq','pp','p','mme','mm','m','n','o'}or re.fullmatch(r'[ivxlcdm]+',word[1],re.I)):continue
            boundaries[match.end()]=match.group(0).strip()
        for s in read(b['segments']['path']):
            if len(s['text'])<160 or s['text'] in seen:continue
            off=s['offset']
            if off not in boundaries or off<1500 or off>len(body)-800:continue
            tail=body[off:off+1200];line=tail.lstrip().splitlines()[0]
            if len(line)<35 or len(re.split(r'\n\s*\n',tail,maxsplit=1)[0])<150:continue
            if re.match(r'^(?:[ivxlcdm]{2,}|chapter|contents|sisällys|sisällysluettelo)\b',s['text']):continue
            seen.add(s['text']);rows.append(dict(**s,book=b['book'],boundary=boundaries[off],quality='punctuation_clause_start_not_abbreviation_not_heading'))
    return rows
def groups(rows,n):
    out=collections.defaultdict(list)
    for r in rows:out[r['text'][:n]].append(r)
    return out
def branches(rows,n):
    return groups(rows,n+1)
def triple_options(rows,n):
    # Exhaust the exact natural possibilities before introducing one join.
    out=[]
    for prefix,rr in groups(rows,n).items():
        bb=branches(rr,n)
        if len(bb)>=3:out.append(dict(prefix=prefix,rows=[v[0]for v in list(bb.values())[:3]],join=False))
    for r in rows:
        if r['text'][n-1]==' ':out.append(dict(prefix=r['text'][:n],rows=[r]*3,join=True))
    return out,'NATURAL_THEN_DISCLOSED_FALLBACK'
def choose_text(books,a,seed):
    rows=pool(books,a);rng=random.Random(seed);rng.shuffle(rows)
    main,mainmode=triple_options(rows,24);deep,deepmode=triple_options(rows,20)
    by5=groups(rows,5);skeletons=[]
    for q in deep:
        prefix=q['prefix'];same5=by5[prefix[:5]]
        # Body4 forks at9; body3/body5 are distinct alternatives at5.
        b4=[r for r in same5 if lcp(r['text'],prefix)==9]
        other=collections.defaultdict(list)
        for r in same5:
            if r['text'][5]!=prefix[5]:other[r['text'][5]].append(r)
        if b4 and len(other)>=2:
            upper=[m for m in main if lcp(m['prefix'],prefix)==2]
            if upper:skeletons.append((q,b4,other,upper))
    if not skeletons:
        return None,dict(status='NO_SKELETON',candidate_starts=len(rows),main_mode=mainmode,deep_mode=deepmode,main_candidates=len(main),deep_candidates=len(deep))
    best=min(int(q['join'])+min(int(m['join'])for m in upper)for q,b4,other,upper in skeletons)
    skeletons=[s for s in skeletons if int(s[0]['join'])+min(int(m['join'])for m in s[3])==best]
    q,b4,other,upper=rng.choice(skeletons);upper=[m for m in upper if int(q['join'])+int(m['join'])==best];m=rng.choice(upper)
    selected=[None]*9;selected[4]=rng.choice(b4)
    choices=rng.sample(list(other),2);selected[3]=rng.choice(other[choices[0]]);selected[5]=rng.choice(other[choices[1]])
    for j,r in zip([0,1,2],m['rows']):selected[j]=r
    for j,r in zip([6,7,8],q['rows']):selected[j]=r
    sources=[];text=[]
    for j,(r,length)in enumerate(zip(selected,L)):
        option=m if j<3 else q if j>=6 else None
        n=24 if j<3 else 20
        if option and option['join']:
            # Three genuinely distinct sentence/clause starts supply three next
            # letters. Choice uses source availability, never any language score.
            first=groups(rows,1);letters=sorted(first)
            selectedletters=random.Random(seed+(0 if j<3 else 100)).sample(letters,3)
            c=selectedletters[j if j<3 else j-6]
            continuation=rng.choice(first[c]);s=r['text'][:n]+continuation['text']
            sources.append(dict(body=j,book=r['book'],offset=r['offset'],prefix_length=n,join=dict(position=n,word_boundary=True,following_is_sentence_clause_start=True,book=continuation['book'],offset=continuation['offset']),segments=[dict(start=0,length=n,book=r['book'],offset=r['offset'],quality=r['quality']),dict(start=n,length=length-n,book=continuation['book'],offset=continuation['offset'],quality=continuation['quality'])]))
        else:
            s=r['text'];sources.append(dict(body=j,book=r['book'],offset=r['offset'],join=None,segments=[dict(start=0,length=length,book=r['book'],offset=r['offset'],quality=r['quality'])]))
        text.append([ABC[a].index(c)for c in s[:length]])
    assert all(lcp(text[i],text[j])==target_lcp(i,j)for i,j in itertools.combinations(range(9),2))
    return text,dict(status='BUILT',A=a,seed=seed,candidate_starts=len(rows),main_mode='ONE_JOIN_FALLBACK'if m['join']else'NATURAL',deep_mode='ONE_JOIN_FALLBACK'if q['join']else'NATURAL',main_natural_candidates=sum(not v['join']for v in main),deep_natural_candidates=sum(not v['join']for v in deep),sources=sources,joins=[s['join']|dict(body=s['body'])for s in sources if s['join']],first32_joins=sum(bool(s['join']and s['join']['position']<32)for s in sources),copied_passages='None added: preserving the book continuation avoids extra seams; nulls preserve every discovered isomorph block of their parent.',scope='Exposed natural-source construction, not an independent owner gate. Source joins are fallback clauses and explicitly disclosed; no random letter edits.')
def null_builder():
    # Extract mathematical definitions only; redirect all writes to this task.
    context=dict(ctx);definitions(ROOT/'scripts/rt1023_nulls.py',['Hit','arr','pattern'],context)
    definitions(ROOT/'scripts/gr1029_helpers.py',['make_null'],context)
    context.update(G=G,ROOT=ROOT,L=L,SHAPE=SHAPE,ctx=context,physical=physical,lcp=lcp)
    source=(ROOT/'scripts/gr1029_helpers.py').read_text();tree=ast.parse(source);node=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=='make_null')
    # Rename only the owned binary, preserving pinned null law and checks.
    code=ast.unparse(node).replace('null1029.dylib','null1040.dylib');exec(compile(code,'null1040','exec'),context)
    return context['make_null']
def build(label='new',pilot=False):
    clock('stage2_start'if not pilot else'stage4_pilot_generation_start')
    res=read(R/'RESERVATIONS1040.json');cases=[];make_null=null_builder()
    for i,a in enumerate([27,27,30,30]):
        role='pilot_reserved'if pilot else'natural_plant';books=[b for b in res['books']if b['role']==role and b['A']==a]
        text,provenance=choose_text(books,a,1040300000+(100 if pilot else 0)+i)
        assert text is not None,('no natural source skeleton',i,provenance)
        rng=random.Random(1040400000+(100 if pilot else 0)+i);w=[rng.randrange(a),rng.randrange(a),0,0];q=list(range(83));rng.shuffle(q)
        ct=physical(83,a,w,q,text=text)[1]
        assert all(lcp(ct[j],ct[k])==target_lcp(j,k)for j,k in itertools.combinations(range(9),2))
        child,certificate=make_null(ct,1040500000+(100 if pilot else 0)+i)
        answer=dict(w=w,q=q,text=text,source=provenance);base=dict(n=83,a=a,ct=ct,cr=[[]for _ in ct])
        for kind,data in [('plant',base),('null',dict(base,ct=child))]:write(G/f'inputs/{label}_{i}_{kind}.json',data)
        write(G/f'answers/{label}_{i}.json',answer);write(G/f'{label}_{i}_null_certificate.json',certificate)
        assert physical(83,a,w,q,ct=ct)[0]==text
        cases.append(dict(case=i,A=a,source=provenance,input=pin(G/f'inputs/{label}_{i}_plant.json'),null=pin(G/f'inputs/{label}_{i}_null.json'),answer=pin(G/f'answers/{label}_{i}.json'),null_certificate=pin(G/f'{label}_{i}_null_certificate.json'),key_seed=1040400000+(100 if pilot else 0)+i))
        print('plant',label,i,'joins',provenance['first32_joins'],flush=True)
    output=R/('PILOT_INPUT_SEAL1040.json'if pilot else'PLANTS1040.json')
    write(output,dict(status='SEALED_BEFORE_GROWTH',cases=cases,utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_any_growth=True,answer_policy='Exposed evaluator answers, procedural separation; no truth or keyword supplied to a growth call.',all_36_forks=True,all_null_checks=True,source_pool='Two disjoint-from-training books per language shared by its two exposed plants; each continuation follows its recorded public-book offset.'))
    clock('stage2_complete'if not pilot else'stage4_pilot_generation_complete')
if __name__=='__main__':build()
