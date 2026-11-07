"""Ordered synthetic admission and positive copy pilot; no Eye input access."""
from m99_1163_models import *
from m99_1163_measure import measures,contract,score,copy_pass,build
from m99_1163_source import construct
def free_source(name,seed,seconds):
    tick=time.monotonic();r=random.Random(seed);key=key_draw(name,seed);cc,neq=union_geometry();roots=set(sum(cc,[]));nb=collections.defaultdict(list)
    for x,y in neq:nb[x].append((y,None));nb[y].append((x,None))
    emission={}
    for b,row in enumerate(cc):
        for t in range(len(row)):
            vals=[value(name,key[phase(name,b,t)],x) for x in B]
            emission[b,t]=vals if t<49 else [chart(b)[x] for x in vals]
        for t,(x,y) in enumerate(zip(row,row[1:])):nb[x].append((y,(b,t,t+1)));nb[y].append((x,(b,t+1,t)))
    for trial in range(256):
        if time.monotonic()-tick>seconds:break
        vals={};empty=False
        for x in sorted(roots,key=lambda x:(-len(nb[x]),r.random())):
            allowed=list(range(27))
            for y,edge in nb[x]:
                if y not in vals:continue
                if edge is None:allowed=[a for a in allowed if a!=vals[y]]
                else:
                    b,t,s=edge;g=emission[b,s][vals[y]];allowed=[a for a in allowed if emission[b,t][a]!=g]
            if not allowed:empty=True;break
            vals[x]=r.choice(allowed)
        if empty:continue
        pt=[[vals[x] for x in row] for row in cc];ct=encode(name,key,pt);assert ct==independent_encode(name,key,pt)
        ms,h=measures(ct)
        if all(contract(ms).values()):
            p=G/f'admission/{name}_FREE.json';write(p,dict(name=name,key=key,plaintext=pt,ciphertext=ct,seed=seed,metrics=ms,checks=contract(ms)))
            return dict(verdict='WITNESS',artifact=pin(p),metrics=ms,trials=trial+1,held_key=True)
    return dict(verdict='CAPPED',seconds=time.monotonic()-tick,scope='Positive free-source traversal only; no design exclusion')
def count_report(name):
    ns=dict(globals());defs(ROOT/'scripts/m96_1141_countgate.py',{'summary','expectation','admission_report'},ns)
    def death(raw):
        ct=[];off=0
        for n in L:ct.append(raw[off:off+n]);off+=n
        return consume(name,ct)['first_death']
    count=ns['admission_report'](label=name,mechanical_count=key_count(name),naming_count=1,alias_classes=key_count(name),reach=[27],first_death=death,seed_base=1163210000+(0 if name=='COSET17' else 100),proof=dict(permutations='Coset slopes have the same quadratic character, mapping the two multiplicative cosets bijectively to opposite cosets;0maps to w. DicksonD5is a permutation since gcd(5,83^2-1)=1, for all nonzero a; all83point tables are enumerated.',aliases='The public27point bank has at least two members of each quadratic character. Two points fix each coset slope and shared shift. A Dickson parameter/shift difference is a degree<=3polynomial, so equality at27points forces identical parameters. Every phase occurs before49, when the outer chart is identity. Changing any phase map changes some source output. No free naming or universal naming gauge.',reach='Exactly27nextglyphs for every fixed key and prefix; no average reach used.'))
    # Reuse the precise sequential-colouring conditioning bound from1158.
    ns2=dict(globals());defs(ROOT/'scripts/m98_1158_stage1.py',{'conditional_count'},ns2)
    cond=[ns2['conditional_count'](name,k) for k in (0,12,24)]
    return dict(id=name,COUNTGATE1141=count,opening_conditioned=cond,admitted=count['admitted'] and cond[0]['log10_expected_classes_upper']<=-6)
def paired_copy(name,seeds,books,seconds_each,prefix):
    rows=[]
    for j,seed in enumerate(seeds):
        key=key_draw(name,seed);path=G/f'{prefix}/{name}_{j}.json'
        result=construct(name,books[j%len(books)],key,seed,seconds_each,path)
        if result['verdict']!='WITNESS':
            rows.append(dict(case=j,seed=seed,source=result,status='CAPPED_SOURCE',pass_positive=False,paired_win=False));continue
        obj=read(path);ct=obj['ciphertext'];null=encode(name,key,obj['plaintext'],commuting=True)
        ms,hits=measures(ct);nm,nh=measures(null)
        # Neither source is redrawn in response to detector features.
        margin=score(ms)-score(nm);pass_=copy_pass(ms);win=margin>0
        np_=G/f'{prefix}/{name}_{j}_commuting.json';write(np_,dict(ciphertext=null,key=key,plaintext=obj['plaintext'],seed=seed))
        rows.append(dict(case=j,seed=seed,status='MEASURED',source=result,positive=ms,null=nm,positive_score=score(ms),null_score=score(nm),margin=margin,pass_positive=pass_,paired_win=win,null_artifact=pin(np_),same_plaintext=True,same_first49=True))
    good=sum(x['pass_positive'] and x['paired_win'] for x in rows)
    return dict(id=name,n=8,rows=rows,successes=good,admitted=good>=6,min_margin=min((x['margin'] for x in rows if 'margin' in x),default=None),median_margin=sorted(x['margin'] for x in rows if 'margin' in x)[len([x for x in rows if 'margin' in x])//2] if any('margin' in x for x in rows) else None,scope='Paired synthetic prior check; source construction uses grammar/opening/flat/no-double constraints only, never detector acceptance or null outcomes.')
def unary(name,key):
    ns=dict(globals());defs(ROOT/'scripts/ud1100_screen.py',{'unary_screen'},ns)
    table=[[[value(name,key[phase(name,b,t)],x) for x in B] for t in range(49)] for b in range(9)]
    result=ns['unary_screen'](table);assert result['admits_F']
    w=result;assert table[w['body']][w['clock']][w['ranks'][0]]==table[w['other_body']][w['other_clock']][w['ranks'][1]]
    return result|dict(status='EXACT_EXISTENTIAL_WITNESS',key=key,scope='One legal full key suffices to disprove a universal absence of the unary motif; no claim for every key.')
def admission(name):
    tick=time.monotonic();catalog(name)
    # Source witness serves the no-double, invariant, core and mask screens.
    witness=free_source(name,1163220000+(0 if name=='COSET17' else 1),12)
    if witness['verdict']!='WITNESS':return dict(id=name,status='CAPPED',first_stop='FREE_SOURCE_WITNESS',source=witness)
    key=read(ROOT/witness['artifact']['path'])['key'];u=unary(name,key)
    c=count_report(name)
    row=dict(id=name,support=dict(upper=83,realized=witness['metrics']['labels']),no_doubles=dict(status='WITNESS',count=0,artifact=witness['artifact']),UNARY_SCREEN1100=u,labelling_invariant=dict(status='WITNESS',metrics=witness['metrics']),CORESCREEN=dict(status='EXACT_PHYSICAL_WITNESS',artifact=witness['artifact'],scope='One full legal source/key satisfies the complete cross-body equality pattern; no transplant of affine naming assumptions.'),MASKSAT=dict(status='EXACT_PHYSICAL_WITNESS',artifact=witness['artifact'],mask49=True),count=c,free_source=witness,ordered_screens=['83_LABEL_SUPPORT','NO_ADJACENT_DOUBLES','UNARY_SCREEN1100','LABELLING_INVARIANT','CORESCREEN','MASKSAT','COUNTGATE1141_IID_AND_OPENING','SOURCESAT1151_G_NAT','COPYSTRUCT1163'])
    if not c['admitted']:return row|dict(status='COUNTGATE_DEATH',first_stop='COUNTGATE1141')
    books=[b['book'] for b in read(R/'SOURCES1163.json')['books']]
    remain=max(1,53-(time.monotonic()-tick));copy=paired_copy(name,list(range(1163200000,1163200008)),books,min(6,remain/8),'copy')
    row['COPYSTRUCT1163']=copy
    if any(r['status']=='CAPPED_SOURCE' for r in copy['rows']):return row|dict(status='CAPPED',first_stop='SOURCESAT1151',scope='Missing source witnesses, no design rejection')
    row['SOURCESAT1151']=dict(status='WITNESS',cases=8,grammar='G_NAT',all_source_windows_verified=True)
    return row|dict(status='ADMITTED' if copy['admitted'] else 'POSITIVE_COPY_DEATH',first_stop=None if copy['admitted'] else 'COPYSTRUCT1163')
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='build':build()
    elif mode=='pilot':
        books=[b['book'] for b in read(R/'SOURCES1163.json')['books']]
        x=paired_copy('COSET17',list(range(1163190000,1163190008)),books,float(sys.argv[3]),'copy_pilot');write(sys.argv[2],x)
    else:write(sys.argv[2],admission(mode))
