"""Reduced-domain exhaustive family oracle and three injected-fault controls."""
from sact970_source import *
import copy
import itertools

def independent_map(family,letter,m,c):
    u=c%m;v=c//m
    if family<2:offset=u
    elif family==2:offset=u+letter
    else:offset=u
    order=list(range(6))
    if family==3 and sum(int(z) for z in bin(letter&v)[2:])%2:order=[0,2,1,4,3,5]
    if family==4:
        round=(letter+v*(letter//3))%5;players=[0]+[1+(j+round)%5 for j in range(5)]
        order=[players[j] for pair in zip(range(3),range(5,2,-1)) for j in pair]
    positions=[(offset+k)%m for k in order]
    result=list(range(m))
    for x,y in zip(positions[::2],positions[1::2]):result[x]=y;result[y]=x
    return result

def probe(family,bank,choices,fixed,tag):
    p=G/'inputs'/f'probe_{tag}.txt';out=G/'outputs'/f'probe_{tag}.json'
    masks=[sum(1<<c for c in row) for row in choices]
    lines=[str(family),' '.join(map(str,bank)),' '.join(map(str,masks)),str(len(fixed))]
    lines+=[' '.join(map(str,row)) for row in fixed]
    p.write_text('\n'.join(lines)+'\n')
    subprocess.run([str(G/'solver'),'--probe',str(p),str(out)],check=True)
    return read(out)

def brute(family,bank,choices,fixed):
    sides=[bank[:14],[p for p in range(83) if p not in bank][:13]]
    classes=3 if family==1 else 1;valid=[]
    for key in itertools.product(*choices):
        ok=True
        for a,p,q in fixed:
            expected=p
            for sid,side in enumerate(sides):
                if p in side:
                    c=key[sid*classes+a%classes]
                    expected=side[independent_map(family,a,len(side),c)[side.index(p)]]
            if expected!=q:ok=False;break
        if ok:valid.append(key)
    return valid

def controls():
    rng=random.Random(970301000);rows=[];tuples=0
    for family in range(5):
        key,_=make_key(family,970301100+family);bank=sorted(key['read'])
        classes=3 if family==1 else 1
        for rep in range(8):
            choices=[]
            for sid,m in enumerate((14,13)):
                for cls in range(classes):choices.append([0,1])
            fixed=[]
            for sid,side in enumerate((bank[:14],[p for p in range(83) if p not in bank][:13])):
                for cls in range(classes):
                    a=cls if family==1 else rng.randrange(27)
                    c=rng.randrange(2)
                    mm=independent_map(family,a,len(side),c)
                    moved=[i for i,v in enumerate(mm) if i!=v]
                    i=rng.choice(moved);target=mm[i]
                    if rep%3==2:target=(target+5)%len(side)
                    fixed.append((a,side[i],side[target]))
            expected=brute(family,bank,choices,fixed);tuples+=2**len(choices)
            actual=probe(family,bank,choices,fixed,f'{family}_{rep}')
            assert actual['ok']==bool(expected)
            if expected:
                want=[sorted({k[g] for k in expected}) for g in range(len(choices))]
                assert actual['alive']==want,(family,rep,actual,want)
            rows.append(dict(family=family,replicate=rep,enumerated=2**len(choices),valid=len(expected),ok=True))
    # Full-size independently replayed supply controls test paths and the
    # family completion together. They are engineering plants, not pilots.
    supplied=[];faults=[]
    for family in range(5):
        ident=f'C2_{NAMES[family]}';p,a=make(ident,family,BOOKS[0],970301500+family)
        path=G/'inputs'/f'{ident}.txt';native_input(path,p,a['source']['pt'],family,15,970301600+family,a['key'])
        old=G/'outputs'/f'{ident}.json'
        result=read(old) if old.with_suffix('.SEAL.json').exists() else run_native(ident,path,15)
        assert result['status']=='SOLVED',result
        legal(result['key']);family_legal(family,result['key'])
        assert encrypt(result['key'],a['source']['pt'])==p['cipher']
        supplied.append(dict(family=family,status=result['status'],seconds=result['seconds']))
        if family==0:
            bad=copy.deepcopy(p);bad['cipher'][0][50]=(bad['cipher'][0][50]+1)%83
            try:assert encrypt(a['key'],a['source']['pt'])==bad['cipher']
            except AssertionError:faults.append('one altered puzzle glyph rejected by independent replay')
            badkey=copy.deepcopy(a['key']);badkey['swaps'][0],badkey['swaps'][1]=badkey['swaps'][1],badkey['swaps'][0]
            # TIED_ONE has identical actions: perturb a single pair while
            # retaining six disjoint legal swaps, so only the family changes.
            side=sorted(badkey['read'])[:14]
            row=badkey['swaps'][0];used=set(sum(row[:3],[]));free=next(x for x in side if x not in used)
            row[0][0]=free
            legal(badkey)
            try:family_legal(family,badkey)
            except AssertionError:faults.append('legal I_ARC action outside tied family rejected')
            bad=copy.deepcopy(p);bad['cipher'][1][24]=bad['cipher'][0][24]
            try:geometry(bad,a['source']['pt'])
            except AssertionError:faults.append('fork moved by one glyph rejected by framing audit')
    assert len(faults)==3
    joint=[]
    for family,name in enumerate(NAMES):
        ident=f'C2_{name}';p=read(G/'inputs'/f'{ident}.json');a=read(G/'answers'/f'{ident}.json')
        p['crib']=copy.deepcopy(a['source']['pt']);p['crib'][3][70]=-1
        p['class_digest']=digest(groups(False));p['fixed']=a['key'];p['answer_id']=ident
        tag=f'JCONTROL2_{name}';path=G/'inputs'/f'{tag}.json';write(path,p)
        out=G/'outputs'/f'{tag}.json'
        result=read(out) if out.with_suffix('.SEAL.json').exists() else run_joint(tag,path,120)
        assert result['status']=='SAT',result
        assert result['plaintext']==a['source']['pt']
        legal(result['key']);family_legal(family,result['key'])
        assert encrypt(result['key'],result['plaintext'])==p['cipher']
        joint.append(dict(family=family,status=result['status'],seconds=result['seconds'],latent_letters=1,correct=1027))
    write(D/'CONTROLS.json',dict(label='CONTROLS_PASS',reduced_domain_cases=len(rows),exhaustive_tuples=tuples,rows=rows,supplied=supplied,joint=joint,injected_faults=faults))
    return read(D/'CONTROLS.json')

if __name__=='__main__':
    boundary('stage1_controls_start');tic=time.monotonic();controls();charge('stage1_probe_and_admin',time.monotonic()-tic-sum(r['seconds'] for r in read(D/'CONTROLS.json')['supplied']));boundary('stage1_controls_end')
