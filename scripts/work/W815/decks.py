"""Cross-check all planted transitions using the four actual decks and a fifth
template deck. Recheck all selected maxima with the other completion algorithm."""
from collections import Counter
import json
from data815 import base, model, select, OUT, packet, CELLS, ARMS
from search import positions,extract,cap
from everywhere import supplied
from charts import materialize,distance,forest
from conditional import groups
from run import save, Timer


def truth(texts,ct,loc,cuts,k,stats):
    strips=[texts['long'][p][c-1:c+34] for p,c in loc]
    template=[]
    for j,col in enumerate(zip(*strips)):
        x,f=Counter(col).most_common(1)[0]
        template.append(x)
        assert f==4-int(j in cuts)
        assert [i for i,y in enumerate(col) if y!=x]==[i for i,t in enumerate(cuts) if t==j]
    p,c=loc[0]
    assert template==texts['absent'][p][c-1:c+34]
    deck=[list(base.D) for i in range(5)]
    u=[f(range(83)) for f in k['U']]

    def move(i,letter):
        deck[i]=[deck[i][a] for a in u[letter]]
    for i,(p,c) in enumerate(loc):
        for x in texts['long'][p][:c-1]:
            move(i,x)
    before=[dict(zip(deck[4],r)) for r in deck[:4]]
    current=before[:]
    obs=extract(ct,loc,35)
    for j,x in enumerate(template):
        for i,col in enumerate(strips):
            y=col[j]
            assert current[i][deck[4][k['slots'][y]]]==obs[i][j]
            assert (current[i][deck[4][k['slots'][x]]]!=obs[i][j])==(cuts[i]==j)
            move(i,y)
        move(4,x)
        for i in range(4):
            new=dict(zip(deck[4],deck[i]))
            if cuts[i]!=j:
                assert new==current[i]
            current[i]=new
    status,(charts,diff,num)=materialize(obs,cuts)
    assert status==4
    for i,(old,new) in enumerate(zip(before,current)):
        f={old[z]:new[z] for z in range(83)}
        true=distance(f)
        assert true==forest(f)<=2
        a,b=charts[2*i:2*i+2]
        forced={a[z]:b[z] for z in a.keys()&b.keys()}
        assert all(f[z]==y for z,y in forced.items())
        low=distance(forced)
        assert low<=true
        stats['cost_%d_%d'%(low,true)]+=1
    clean=[]
    for n in (28,35):
        count=0
        for j in range(36-n):
            ok=len({tuple(groups(r[j:j+n])) for r in obs})==1
            if ok:
                count+=1
                if any(j<=t<j+n for t in cuts):
                    clean.append(n)
        stats['matching_'+str(n)]+=count>0
        stats['matching_with_changes_'+str(n)]+=n in clean


def run():
    t=Timer()
    results={}
    for cell in CELLS:
        label=cell[0]+str(cell[1])
        logs=json.loads((OUT/(label+'.json')).read_text())
        stats=Counter()
        for i in range(300):
            texts,loc,cuts,k,_=packet(*cell,i)
            assert logs[i][:3]==[i,list(map(list,loc)),list(cuts)]
            for j,arm in enumerate(ARMS,3):
                ct=model.encode(texts[arm],k)
                if arm=='long':
                    truth(texts,ct,loc,cuts,k,stats)
                anchors,menu,_=select(ct)
                m,peak,delta,record=logs[i][j]
                assert m==menu
                assert anchors=={tuple(map(tuple,v)):l for v,l,x in record}
                if not record:
                    assert peak==[0,0,0]
                    stats['empty']+=1
                for raw,span,maxima in record:
                    v=tuple(map(tuple,raw))
                    n=maxima[-1]
                    if n:
                        assert any(supplied(extract(ct,w,n))==3 for w in positions(ct,v,n,reverse=True))
                        stats['lower']+=1
                    h=n+1 if n else 28
                    for w in positions(ct,v,h,reverse=True):
                        assert supplied(extract(ct,w,h))<3
                        stats['no_longer']+=1
                    stats['alignments']+=1
        results[label]=stats
        print(label,stats,t.end()['cpu'],flush=True)
        save('decks',dict(cells=results,timing=t.end()))


if __name__=='__main__':
    cap()
    run()
