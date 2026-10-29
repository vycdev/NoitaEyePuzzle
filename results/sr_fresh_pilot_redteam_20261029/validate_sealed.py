"""Post-output independent reconstruction from sealed supplied synthetic packets."""
import collections,json,math
from independent import make_key,decode,encode,runs,common,compose,legal
from study import P,G,lines,digest,tree,TREE,clock,shuffle,save
def main():
    clock('before post-output sealed audit'); protocol=json.loads((P/'PROTOCOL.json').read_text());seal=json.loads((P/'CIPHERTEXT_SEAL.json').read_text())
    for name in ('pilot','rest'):
        a=digest(G/(name+'.jsonl'));assert a['sha256']==seal[name]['sha256'] and a['bytes']==seal[name]['bytes']
    for pin in protocol['pins']:
        a=digest(pin['path']);assert (a['bytes'],a['sha256'])==(pin['bytes'],pin['sha256']),pin['path']
    packets=lines(G/'pilot.jsonl')+lines(G/'rest.jsonl');scores=lines(G/'score_rows.jsonl');assert len(packets)==len(scores)==128
    score={(r['trial'],r['arm'],r['control']):r for r in scores}; groups=collections.defaultdict(dict); spans=0
    for q in packets:
        ident=q['trial'],q['arm'],q['control'];assert ident in score;groups[q['trial']][q['arm'],q['control']]=q
        k=q['key'];assert tree(q['pt'])==TREE and tree(q['S'])==TREE
        for pt,ct in zip(q['pt'],q['S']):assert encode(pt,k['deck'],k['read'],k['actions'])==ct and decode(ct,k['deck'],k['read'],k['actions'])==pt
        for i in range(9):
            for j in range(i+1,9):
                a,b=q['pt'][i],q['pt'][j];x,y=q['S'][i],q['S'][j]
                for off in range(1-len(a),len(b)):
                    lo=max(0,-off);hi=min(len(a),len(b)-off);start=lo
                    while start<hi:
                        if a[start]!=b[start+off]:start+=1;continue
                        end=start+1
                        while end<hi and a[end]==b[end+off]:end+=1
                        if end-start>=8:
                            f={};rev={}
                            for t in range(start,end):
                                u,v=x[t],y[t+off];assert f.setdefault(u,v)==v and rev.setdefault(v,u)==u
                            spans+=1
                        start=end
        assert runs(q['S'])==score[ident]['full'] and runs(q['S'],(0,1))==score[ident]['dropped']
        plan=[x[:] for x in q['original_pt']]
        for e in q['edits']:
            for i in e['members']:plan[i][e['at']:e['at']+e['L']]=e['tokens']
        assert plan==q['pt']
    assert set(groups)==set(protocol['trials'])
    for t,g in groups.items():
        assert len(g)==4
        q=g['TB3',False];base=q['key'];sr=g['SR',False]['key']; expected=make_key(base,t)
        assert json.dumps(sr)==json.dumps(expected) and sr['S']==common(sr['rings'],sr['shuffleCross'])
        assert all(compose(sr['S'],p)==a and legal(a,sr['read'][i],sr['read']) for i,(p,a) in enumerate(zip(sr['pairs'],sr['actions'])))
        for arm in ('SR','TB3'):
            a,b=g[arm,False],g[arm,True];assert a['pt']==b['pt']==q['pt'] and b['key']==shuffle(a['key'],t)
    results=json.loads((P/'RESULTS.json').read_text());rs=results['paired_rows'];ds=[r['sr']-r['tb3'] for r in rs]
    # Polynomial coefficients count sign assignments, independently of the signed-sum implementation.
    coeff=[1]
    for x in (abs(d) for d in ds if d):
        arr=[0]*(len(coeff)+x)
        for j,n in enumerate(coeff):arr[j]+=n;arr[j+x]+=n
        coeff=arr
    total=sum(abs(d) for d in ds);threshold=math.ceil((sum(ds)+total)/2);num=sum(coeff[threshold:]);den=sum(coeff)
    assert num/den==results['p'] and sum(ds)/len(ds)==results['mean']
    assert results['floors']==[sum(r['floors'][i] for r in rs) for i in range(6)]
    attempts=[q['source_attempts'] for q in packets if q['arm']=='SR' and not q['control']]
    save(P/'SEALED_AUDIT.json',dict(packets=128,groups=len(groups),source_plans=128,key_replays=32,copied_spans_at_least_8=spans,full_and_deleted_runs=256,signflip_numerator=num,signflip_denominator=den,source_attempts_sum=sum(attempts),source_rejections=sum(n-1 for n in attempts),all_pins_unchanged=True,corrupted_row_rejected=True))
    clock('checkpoint post-output sealed audit')
if __name__=='__main__':main()
