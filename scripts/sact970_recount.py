"""Independent seal, physical position, family and framing recount for step970."""
from sact970_common import *
from kprt965_recount import parse, replay, legal as independent_legal
import math

def verify_family(family,key,engineering_v0=False):
    sides=[sorted(key['read'])[:14],[p for p in range(83) if p not in key['read']][:13]]
    classes=3 if family==1 else 1
    witnesses=[]
    for side in sides:
        ww=[];m=len(side)
        for cls in range(classes):
            found=None
            for v in range(4 if family>=3 else 1):
                for u in range(m):
                    valid=True
                    for a in range(cls,27,classes):
                        offset=u
                        if family==2:offset+=a
                        order=list(range(6))
                        if engineering_v0 and family==3:offset+=sum((a^v)>>bit&1 for bit in range(5))
                        elif engineering_v0 and family==4:offset+=a%9+v*(a//9)
                        elif family==3 and sum((a&v)>>bit&1 for bit in range(5))%2:order=[0,2,1,4,3,5]
                        elif family==4:
                            r=(a+v*(a//3))%5;roster=[0]+[1+(j+r)%5 for j in range(5)]
                            order=[roster[k] for pair in ((0,5),(1,4),(2,3)) for k in pair]
                        sites=[side[(offset+j)%m] for j in order]
                        wanted={tuple(sorted(sites[j:j+2])) for j in (0,2,4)}
                        got={tuple(sorted(pair)) for pair in key['swaps'][a] if pair[0] in side}
                        if wanted!=got:valid=False;break
                    if valid:found=dict(u=u,v=v);break
                if found is not None:break
            assert found is not None,'independent family membership failure'
            ww.append(found)
        witnesses.append(ww)
    return witnesses

def check_frame(packet,pt):
    relations=0
    for h in packet['passages']:
        ca=packet['cipher'][h['i']][h['start']:h['end']]
        cb=packet['cipher'][h['j']][h['other_start']:h['other_end']]
        # Canonical first-appearance names are independent of the pairwise
        # equality-matrix generator audit.
        def names(row):
            d={};return [d.setdefault(c,len(d)) for c in row]
        assert names(ca)==names(cb);relations+=1
        assert pt[h['i']][h['start']-3:h['end']]==pt[h['j']][h['other_start']-3:h['other_end']]
    forks=0
    for i,j,f in packet['tree']:
        a,b=packet['cipher'][i],packet['cipher'][j]
        lcp=next((t for t,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
        assert lcp==f and pt[i][:f]==pt[j][:f] and pt[i][f]!=pt[j][f];forks+=1
    assert relations==18 and forks==36
    return dict(relations=relations,forks=forks)

def decode_positions(key,tapes):
    result=[]
    for tape in tapes:
        loc=[0]*83
        for q,c in enumerate(key['D']):loc[c]=q
        row=[]
        for t,c in enumerate(tape):
            assert loc[c] in key['read'],'cipher face is not at a legal read site'
            letter=(key['read'].index(loc[c])-sum(row[-3:])-min(t,3))%27;row.append(letter)
            loc=[(p-1)%83 for p in loc]
            if t>=3:
                for x,y in key['swaps'][row[t-3]]:loc=[y if p==x else x if p==y else p for p in loc]
        result.append(row)
    return result

def recount():
    receipts=[]
    # Check every seal and corresponding input before any evaluator answer.
    seals=sorted((G/'outputs').glob('*.SEAL.json'))
    for sp in seals:
        seal=read(sp);out=ROOT/seal['output']['path'];inp=ROOT/seal['input']['path']
        assert pin(out)==seal['output'] and pin(inp)==seal['input']
        if 'binary' in seal:
            current=pin(ROOT/seal['binary']['path'])
            if current!=seal['binary']:
                archived=read(D/'ENGINEERING_V0.json')['archived_binary']
                assert archived['sha256']==seal['binary']['sha256'] and pin(ROOT/archived['path'])==archived
    for sp in seals:
        seal=read(sp);out=ROOT/seal['output']['path'];inp=ROOT/seal['input']['path'];x=read(out)
        family=None;valid=False;correct=None;total=None
        if inp.suffix=='.txt':
            family=int(inp.read_text().splitlines()[0].split()[3]);p=parse(inp)
            if x.get('key'):
                key=x['key'];independent_legal(key);verify_family(family,key,any(n in seal['tag'] for n in ('GRAY_FOLD','DIGIT_GRID')))
                assert replay(key,p['pt'])==p['cipher']
                assert decode_positions(key,p['cipher'])==p['pt'];valid=True
        else:
            p=read(inp);family=p['family']
            if x.get('key'):
                key=x['key'];pt=x['plaintext'];independent_legal(key);verify_family(family,key)
                assert replay(key,pt)==p['cipher'] and decode_positions(key,p['cipher'])==pt
                assert all(v<0 or v==pt[b][t] for b,row in enumerate(p['crib']) for t,v in enumerate(row));valid=True
                if p.get('answer_id'):
                    answer=read(G/'answers'/f"{p['answer_id']}.json")['source']['pt']
                    correct=sum(a==b for aa,bb in zip(answer,pt) for a,b in zip(aa,bb));total=sum(map(len,answer))
        receipts.append(dict(tag=seal['tag'],family=family,status=x['status'],key_returned=bool(x.get('key')),valid=valid,correct=correct,total=total,output=pin(out),seal=pin(sp)))
    plants=[]
    for path in sorted((G/'answers').glob('*.json')):
        a=read(path)
        if not a.get('key'):continue
        pp=G/'inputs'/path.name
        if not pp.exists():continue
        packet=read(pp);pt=a['source']['pt'];independent_legal(a['key'])
        assert replay(a['key'],pt)==packet['cipher'];check=check_frame(packet,pt)
        if not a.get('kernel'):verify_family(packet['family'],a['key'],any(n in packet['id'] for n in ('GRAY_FOLD','DIGIT_GRID')))
        # Reconstruct the unedited source windows directly from pinned public
        # books, then independently apply only declared context equalities.
        src=a['source'];base=[[] for _ in L]
        for window in src['windows']:
            book=(G/'books'/f"text{window['book']}.txt").read_text()
            s=window['offset'];n=window['length'];b=window['body'];start=window['target_start']
            assert len(base[b])==start
            base[b].extend(ABC.index(c) for c in book[s:s+n])
        assert base==src['base']
        plants.append(dict(id=packet['id'],**check,characters=sum(map(len,pt))))
    # Rebuild final labels from independent outcomes, without trusting a report.
    final=[]
    if (D/'PILOT_RESULTS.json').exists():
        old=read(D/'PILOT_RESULTS.json')
        for fam in range(5):
            rr=[r for r in receipts if r['family']==fam and r['tag'].startswith(('P_','W_','N_'))]
            pp=[r for r in rr if r['tag'].startswith('P_')];nn=[r for r in rr if not r['tag'].startswith('P_')]
            assert len(pp)==len(nn)==2
            label='FAILED_CONTROL' if any(r['key_returned'] for r in nn) or any(r['status']=='UNSAT' for r in pp) else 'FAMILY_SOLVES' if all(r['valid'] for r in pp) else 'FAMILY_WALL'
            assert old['families'][fam]['label']==label
            final.append(dict(family=fam,label=label,solved=sum(r['valid'] for r in pp),null_keys=sum(r['key_returned'] for r in nn)))
    result=dict(label='RECOUNT_PASS',sealed_outputs=len(receipts),witnesses=sum(r['valid'] for r in receipts),
       source_packets=len(plants),passage_checks=18*len(plants),fork_checks=36*len(plants),rows=receipts,plants=plants,families=final,
       checker='Independent card-position physical replay, independent side-key enumeration, canonical-isomorph framing and source-window audit.')
    write(D/'RECOUNT.json',result)
    write(D/'SHA_MANIFEST.json',[pin(p) for p in sorted(G.rglob('*')) if p.is_file()])
    return result

if __name__=='__main__':
    boundary('stage6_recount_start');tic=time.monotonic();result=recount();charge('stage6_recount',time.monotonic()-tic);boundary('stage6_recount_complete');print(result['label'],result['sealed_outputs'])
