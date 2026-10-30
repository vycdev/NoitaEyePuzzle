from core738 import *

def involutions(n):
    h=[-1]*n
    def visit():
        if -1 not in h:yield h.copy();return
        x=h.index(-1);h[x]=x;yield from visit();h[x]=-1
        for y in range(x+1,n):
            if h[y]<0:
                h[x]=y;h[y]=x;yield from visit();h[x]=h[y]=-1
    yield from visit()
def predicate(k,h,pair):
    sig=list(range(k['a']));p,q=pair;sig[p],sig[q]=q,p
    return (set(h[x] for x in k['F'])==set(k['F']) and
        all(h[k['read'][a]]==k['read'][sig[a]] for a in range(k['a'])) and
        all(compose(h,k['actions'][a])==compose(k['actions'][sig[a]],h) for a in range(k['a'])))
def main():
    clock('stage1_before');w=read('generated/beyond_root_witnesses.json')['rows'][0]
    answer=read('generated/packets/732400000.answer.json');k=answer['key'];v=w['key'];text=answer['plaintext']
    order=list(dict.fromkeys(x for b in text for x in b));pm=[order[x] for x in w['anatomy']['best_naming']];ii=inv(pm)
    d=v['deck'];di=inv(d)
    vk={**v,'deck':list(range(k['n'])),'S':compose(d,compose(v['S'],di)),
        'read':[d[v['read'][ii[a]]] for a in range(k['a'])],
        'actions':[compose(d,compose(v['actions'][ii[a]],di)) for a in range(k['a'])],
        'pairs':[[[d[x],d[y]] for x,y in v['pairs'][ii[a]]] for a in range(k['a'])], 'F':sorted(d[x] for x in v['F'])}
    pt=split([pm[x] for x in w['plaintext']],[len(b) for b in text]);h=compose(inv(k['actions'][0]),vk['actions'][0]);pair=(2,3)
    assert predicate(k,h,pair) and compose(h,h)==list(range(k['n']))
    kk,pp=twist(k,text,pair,h)
    assert {x:y for x,y in kk.items() if x!='pairs'}=={x:y for x,y in vk.items() if x!='pairs'}
    assert [[sorted(p) for p in row] for row in kk['pairs']]==[[sorted(p) for p in row] for row in vk['pairs']]
    assert pp==pt and encode(k,text)==physical(kk,pt)
    m=metric(text,pt,k['a']);assert m['changed']==21
    cells=[]
    for b,t in m['cells']:
        group=[j for j in range(9) if len(text[j])>t and text[j][:t+1]==text[b][:t+1]]
        cells.append(dict(body=b,clock=t,truth=text[b][t],rival=pt[b][t],shared_opening_node=group if len(group)>1 else [],odd=t%2==1))
    tests=[]
    for n in (5,7,11):
        key=constructed(n,3);hs=list(involutions(n));checks=0;words=0
        for pair in itertools.combinations(range(3),2):
            expected=[z for z in hs if predicate(key,z,pair)];got=symmetry(key,pair)
            assert bool(expected)==(got is not None)
            if got is not None:assert got in expected
            checks+=len(hs)
            for h0 in expected:
                for word in itertools.product(range(3),repeat=4):
                    alt,tx=twist(key,[list(word)],pair,h0)
                    assert legal(alt) and encode(key,[word])==physical(alt,tx)
                    odd=sum(t%2 and a in pair for t,a in enumerate(word));even=sum(not t%2 and a in pair for t,a in enumerate(word))
                    assert metric([word],tx,3)['changed']==min(odd,even)
                    words+=1
        tests.append(dict(N=n,A=3,involutions=len(hs),predicate_checks=checks,word_checks=words,status='PASS'))
    save('MECHANISM.json',dict(status='PROVED',witness_id=w['id'],H=h,pair=[2,3],normalized_truth=k,normalized_rival=vk,
        readers_equal=k['read']==vk['read'],actions_changed=[i for i in range(4) if k['actions'][i]!=vk['actions'][i]],
        decks_equal=k['deck']==vk['deck'],original_coordinate_decks_equal=k['deck']==v['deck'],metric=m,cells=cells,
        odd_pair=sum(t%2 and a in (2,3) for b in text for t,a in enumerate(b)),
        even_pair=sum(not t%2 and a in (2,3) for b in text for t,a in enumerate(b)),
        brute_force=tests,checkpoint=clock('stage1_checkpoint')))
    print('PROVED',m['changed'],tests,flush=True)
if __name__=='__main__':main()
