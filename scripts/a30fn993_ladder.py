"""Fresh synthetic opening ladder; all outputs sealed before answer grading."""
from a30fn993_common import *
from a30fn993_models import CATALOG,encode
from a30fn993_physical import replay
from a30fn993_source import packet,provenance
from a30fn993_nulls import null904
from a30fn993_search import batch,hits

ORDER=['M61_A4','M61_A1','CL']
SHAPES={'1X':OPEN,'1_25X':[int(1.25*n)for n in OPEN],'SW':[24,24,24,5,9,5,40,40,40]}

def main():
    clock('stage2_before');assert all(r['status']=='PASS'for r in read(R/'A27_BUILD_CONTROLS993.json')['rows'])
    write(R/'LADDER_FREEZE993.json',dict(order=ORDER,shapes=SHAPES,letters={k:sum(v)for k,v in SHAPES.items()},plants=4,cap_seconds=60,action_domain='full nominal domains, free83card naming, parameterized981engine/988adapter; nosearchheuristicchange',seeds=dict(source='993100000+1000j+i',key='993110000+1000j+i',wrong='993130000+1000j+i',null='993200000+1000j+4i'),source='four fresh disjoint books in FRESHNESS993; same plants at all three rungs',labels='P_1X if>=3/4 exact selected complete physical witnesses at1X and all four wrong and all four null calls exhaustive empty; else P_1_25X under same rule; else P_SW under same rule; else P_NONE. Every rung is run, including SW positive control. Caps are unresolved, never rejections.',selection='numeric keyword then naming; no language score',sealing='All36outputs per prior sealed before evaluator answer reads; procedural same-executor separation, not OS blindness',stop='No new prior unless36full60s calls/2 plus180s reserve fit stage6000s and totalmachine18000s. Finish each admitted prior completely.'))
    controls=read(R/'ADAPTER_CONTROLS993.json')['rows'];results=[]
    for j,model in enumerate(ORDER):
        if next(x for x in controls if x['model']==model)['status']!='PASS':
            results.append(dict(model=model,label='FAILED_CONTROL'));continue
        if elapsed()+1260>=6000 or used()+2340>=18000:
            results.append(dict(model=model,label='NOT_RUN_TIME_LIMIT',blocker='Insufficient remaining Stage2 deadline for complete36call prior at frozen60s caps'));continue
        clock('stage2_prior_before',model=model)
        spec=next(x for x in CATALOG if x['id']==model);prepared=[];certs=[]
        for i,book in enumerate(read(R/'FRESHNESS993.json')['ladder_books']):
            source=packet('A30',book['book'],993100000+1000*j+i);provenance(source)
            wrong=packet('A30',book['book'],993130000+1000*j+i)
            rng=random.Random(993110000+1000*j+i);w=[rng.choice(d)for d in spec['domains']];q=list(range(83));rng.shuffle(q)
            ct=encode(model,w,q,source['plaintext']);replay(model,w,q,source['plaintext'],ct);validate_framing(ct)
            assert all(a!=b for body in ct for a,b in zip(body,body[1:]))
            nul,cert=null904(ct,993200000+1000*j+4*i,source['pairs']);assert nul is not None,cert
            certs.append(dict(model=model,plant=i,**cert))
            write(G/'answers'/f'ladder_{model}_{i}.json',dict(source=source,w=w,q=q))
            for rung,shape in SHAPES.items():
                crib=[b[:n]for b,n in zip(source['plaintext'],shape)];bad=[b[:n]for b,n in zip(wrong['plaintext'],shape)]
                for kind,cipher,c in [('plant',ct,crib),('wrong',ct,bad),('null',nul,crib)]:
                    prepared.append(dict(name=f'ladder_{model}_{rung}_{i}_{kind}',model=model,ct=cipher,crib=c,rung=rung,plant=i,kind=kind))
        write(G/'inputs'/f'ladder_{model}.json',prepared)
        write(R/f'LADDER_NULLS_{model}.json',certs)
        write(R/f'LADDER_INPUT_SEAL_{model}.json',dict(packets_sha256=sha(G/'inputs'/f'ladder_{model}.json'),answers={str(i):sha(G/'answers'/f'ladder_{model}_{i}.json')for i in range(4)},before_solver=True))
        ss=[]
        for off in range(0,len(prepared),2):
            pp=prepared[off:off+2]
            ss+=batch([{k:p[k]for k in ['name','model','ct','crib']}for p in pp])
            clock('stage2_pair_checkpoint',model=model,calls=len(ss))
        write(R/f'LADDER_OUTPUT_SEAL_{model}.json',dict(outputs={s['name']:s['output_sha256']for s in ss},before_grade=True))
        rows=[]
        for p,s in zip(prepared,ss):
            ans=read(G/'answers'/f'ladder_{model}_{p["plant"]}.json');hh=sorted(hits(p['name']),key=lambda h:(h['w'],h['q']))
            exact=bool(hh)and hh[0]['text']==ans['source']['plaintext']
            correct=sum(a==b for x,y in zip(hh[0]['text'],ans['source']['plaintext'])for a,b in zip(x,y))if hh else 0
            rows.append(dict(name=p['name'],rung=p['rung'],plant=p['plant'],kind=p['kind'],exact=exact,correct=correct,summary=s))
        summary=[]
        for rung in SHAPES:
            rr=[r for r in rows if r['rung']==rung];bad=[r for r in rr if r['kind']!='plant'];times=sorted(r['summary']['wall_seconds']for r in rr if r['kind']=='wrong')
            count=sum(r['exact']for r in rr if r['kind']=='plant');clean=all(r['summary']['status']=='EMPTY'for r in bad)
            summary.append(dict(rung=rung,exact=count,plants=4,controls_clean=clean,wrong_keys=sum(r['summary']['hits']for r in bad if r['kind']=='wrong'),null_keys=sum(r['summary']['hits']for r in bad if r['kind']=='null'),caps=sum(not r['summary']['exhaustive']for r in rr),wrong_median=(times[1]+times[2])/2,wrong_p95=times[3],wrong_times=times,passed=count>=3 and clean))
        shortest=next((r for r in summary if r['passed']),None)
        result=dict(model=model,label='P_'+shortest['rung']if shortest else'P_NONE',shortest=shortest,summary=summary,rows=rows)
        results.append(result);write(R/f'LADDER_{model}.json',result)
        write(R/'LADDER993.json',dict(rows=results,complete=len(results)==3,gate_credit=0,eye_calls=0))
        clock('stage2_prior_checkpoint',model=model,label=result['label'])
    write(R/'LADDER993.json',dict(rows=results,complete=len(results)==3,gate_credit=0,eye_calls=0))
    clock('stage2_checkpoint')

if __name__=='__main__':main()
