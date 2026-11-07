"""Ordered exact support/count/source/core-copy admission; synthetic only."""
from m100_1169_models import *
from m100_1169_measure import measures,contract,score,copy_pass,build
from m100_1169_source import construct

def free_source(name,seed,seconds):
    tick=time.monotonic();rng=random.Random(seed);key=key_draw(name,seed);cc,neq=union_geometry();roots=set(sum(cc,[]));nb=collections.defaultdict(list)
    for x,y in neq:nb[x].append((y,None));nb[y].append((x,None))
    emission={}
    for b,row in enumerate(cc):
        for t in range(len(row)):
            vals=[value(name,key[phase(name,b,t)],x) for x in B];emission[b,t]=vals if t<49 else [chart(b)[x] for x in vals]
        for t,(x,y) in enumerate(zip(row,row[1:])):nb[x].append((y,(b,t,t+1)));nb[y].append((x,(b,t+1,t)))
    for trial in range(256):
        if time.monotonic()-tick>seconds:break
        vals={}
        for x in sorted(roots,key=lambda x:(-len(nb[x]),rng.random())):
            allowed=list(range(27))
            for y,edge in nb[x]:
                if y not in vals:continue
                if edge is None:allowed=[a for a in allowed if a!=vals[y]]
                else:
                    b,t,s=edge;g=emission[b,s][vals[y]];allowed=[a for a in allowed if emission[b,t][a]!=g]
            if not allowed:break
            vals[x]=rng.choice(allowed)
        else:
            pt=[[vals[x] for x in row] for row in cc];ct=encode(name,key,pt);assert ct==independent_encode(name,key,pt)
            m,_=measures(ct);checks={k:v for k,v in contract(m).items() if k not in ('labelling_invariant','copies','core_copy')}
            if all(checks.values()):
                p=G/f'admission/{name}_FREE.json';write(p,dict(name=name,key=key,plaintext=pt,ciphertext=ct,seed=seed,metrics=m,checks=checks))
                return dict(verdict='WITNESS',grammar='G_FREE',artifact=pin(p),metrics=m,trials=trial+1,seconds=time.monotonic()-tick,held_key=True)
    return dict(verdict='CAP',grammar='G_FREE',seconds=time.monotonic()-tick,scope='Sufficient positive builder only; failure never rejects.')

def count_report(name):
    ns=dict(globals());defs(ROOT/'scripts/m96_1141_countgate.py',{'summary','expectation','admission_report'},ns)
    def death(raw):
        ct=[];off=0
        for n in L:ct.append(raw[off:off+n]);off+=n
        return consume(name,ct)['first_death']
    report=ns['admission_report'](label=name,mechanical_count=paid_count(name),naming_count=1,alias_classes=key_count(name),reach=[27],first_death=death,seed_base=1169210000+1000*list(DESIGNS).index(name),proof=dict(reach='All four constructions are83-point permutations. Thus exactly27nextglyphs for every fixed key and prefix. This is not an averaged reachable count.',aliases=read((G/f'catalog_{name}').with_suffix('.census.json')),opening='Common bijection at every opening clock preserves the complete source tree and mask; at most four earlier root neighbours each forbid one of27 ranks. No prefix/carry primer. Naming is fixed explicitly; no gauge quotient pays for arbitrary unknown naming.'))
    ns2=dict(globals());defs(ROOT/'scripts/m98_1158_stage1.py',{'conditional_count'},ns2)
    cond=[ns2['conditional_count'](name,k) for k in (0,12,24)]
    return dict(COUNTGATE1141=report,opening_conditioned=cond,admitted=report['admitted'] and cond[0]['log10_expected_classes_upper']<=-6)

def admission(name):
    clock('admission_before',design=name)
    idx=list(DESIGNS).index(name);free=free_source(name,1169220000+idx,90)
    row=dict(id=name,support=free,ordered_chain=['PRINTED_SUPPORT83_AND_NO_DOUBLES_UNDER_OPENING_TREE','COUNTGATE1141_OPENING_CONDITIONED','SOURCESAT1151','COPYCORE1169'])
    if free['verdict']!='WITNESS':return row|dict(status='CAP',first_death=None,unresolved_stage='PRINTED_SUPPORT_WITNESS')
    catalog(name);cnt=count_report(name);row['count']=cnt
    if not cnt['admitted']:return row|dict(status='EXACT_COUNT_DEATH',first_death='COUNTGATE1141')
    book=read(R/'SOURCES1169.json')['books'][idx]['book'];key=key_draw(name,1169230000+idx);path=G/f'admission/{name}_NAT.json'
    src=construct(name,book,key,1169230000+idx,90,str(path));row['SOURCESAT1151']=src
    if src['verdict']!='WITNESS':return row|dict(status='CAP',first_death=None,unresolved_stage='SOURCESAT1151_G_NAT')
    obj=read(path);m,detail=measures(obj['ciphertext']);write(G/f'admission/{name}_core.json',detail)
    pilot=read(R/'COPYCORE_PILOT1169.json');qualified=pilot['kill_qualified'];pass_=copy_pass(m)
    row['COPYCORE1169']=dict(score=score(m),metrics=m,passed=pass_,binding=qualified,source_selected_without_copy_score=True,details=pin(G/f'admission/{name}_core.json'))
    return row|dict(status='ADMITTED' if pass_ or not qualified else 'COPYCORE_SOURCE_CONTRACT_DEATH',first_death=None if pass_ or not qualified else 'COPYCORE1169')
if __name__=='__main__':
    if sys.argv[1]=='build':build()
    else:write(sys.argv[2],admission(sys.argv[1]))
