"""Post-seal independent structure/plan audit and empty-directory replay."""
import copy
import itertools
import json
from collections import Counter,defaultdict
from serializer import S
from physical import codec,verify

def independent_tree(seqs):
    pairs=[]
    for i in range(9):
        for j in range(i+1,9):
            unequal=[t for t in range(min(len(seqs[i]),len(seqs[j]))) if seqs[i][t]!=seqs[j][t]]
            pairs.append(unequal[0] if unequal else min(len(seqs[i]),len(seqs[j])))
    nodes={}
    for d in set(pairs):
        groups=defaultdict(list)
        for i,s in enumerate(seqs):groups[tuple(s[:d])].append(i)
        for members in groups.values():
            if len(members)<2:continue
            children=defaultdict(list)
            for i in members:children[seqs[i][d] if d<len(seqs[i]) else -1].append(i)
            if len(children)>1:nodes[tuple(members)]=(d,len(children))
    return pairs,nodes

def power(g,e):
    answer=[]
    for x in range(len(g)):
        at=x
        for _ in range(e):at=g[at]
        answer.append(at)
    return answer

def plans(qs):
    originals=[q for q in qs if not q['control']];by={(q['trial'],q['id']):q for q in originals};checks=Counter();cge_ticks=0;unforced_stem_nodes=0
    for q in qs:
        ds,nodes=independent_tree(q['S']);expected=S.tree(q['S'])
        assert ds==expected['depths']
        assert nodes=={tuple(x['members']):(x['depth'],x['arity']) for x in expected['nodes']}
        checks['independent_ciphertext_trees']+=1
        if q['control']:continue
        base=by[q['trial'],'B0'];assert q['key']==base['key']
        if q['id']=='B0':continue
        meta=q['mechanism'];tokens=meta['leader_tokens'];assert len(tokens)==32
        expected=[tokens+s[32:] for s in base['pt']]
        if q['id']=='STB':
            for node in meta['nodes']:
                assert node['at']>node['parent']
                if node['censored']:assert node['at']>=32;continue
                assert len(node['children'])==2 and sorted(sum(node['children'],[]))==sorted(node['members'])
                assert node['letters'][0]!=node['letters'][1];unforced_stem_nodes+=1
                for members,a in zip(node['children'],node['letters']):
                    for i in members:expected[i][node['at']]=a
            assert not any(q['events'])
        elif q['id']=='RI3':
            ts=meta['times'];assert len(ts)==3 and ts[0]>=1 and ts[0]<ts[1]<ts[2]
            prefixes={}
            for i,indicator in enumerate(meta['indicators']):
                assert len(indicator)==3 and all(x in [0,1,2] for x in indicator)
                assert [e['at'] for e in q['events'][i]]==[t for t in ts if t<32]
                for e in q['events'][i]:
                    prefix=tuple(e['prefix']);assert list(prefix)==indicator[:len(prefix)]
                    if prefix[-1]==0:assert e['P']==list(range(83))
                    if prefix in prefixes:assert prefixes[prefix]==e['P']
                    prefixes[prefix]=e['P']
        elif q['id']=='CGE':
            g=meta['g'];assert sorted(g)==list(range(83))
            at=0;visited=[]
            while at not in visited:visited.append(at);at=g[at]
            assert len(visited)==83 and at==0
            for i,e in enumerate(meta['exponents']):
                assert 0<=e<83
                if meta['at']<32:
                    event,=q['events'][i];assert event['at']==meta['at'] and event['P']==power(g,e)
                else:assert not q['events'][i]
            # Unconditional deck relation after the common-source release. Guard
            # affects only the emission bank, so the underlying decks still obey it.
            decks=[q['key']['deck'][:] for _ in range(9)]
            for t in range(32):
                if t==meta['at']:
                    for i in range(9):decks[i]=[power(g,meta['exponents'][i])[x] for x in decks[i]]
                if t>=meta['at']:
                    for i in range(1,9):
                        p=power(g,(meta['exponents'][i]-meta['exponents'][0])%83)
                        assert decks[i]==[p[x] for x in decks[0]];cge_ticks+=1
                for i in range(9):decks[i]=[decks[i][p] for p in q['key']['actions'][q['pt'][i][t]]]
        assert q['pt']==expected
        checks['source_and_indicator_plans']+=1
    checks.update(cge_underlying_deck_relations=cge_ticks,realized_binary_branch_nodes=unforced_stem_nodes)
    return dict(checks)

def coset_controls(qs):
    # A legal83-card K0/TC8 physical instrument: all eight transpositions cancel,
    # common+1 shuffle, three independent readers, constant supplied plaintext.
    n=83;g=[(x+1)%n for x in range(n)];deck=list(range(n));tape=[[10,11]]*8
    k=dict(id='K0',deck=deck,read=[0,2,4],S=g,tapes=[tape]*3,actions=[g]*3)
    events=[[dict(at=0,P=power(g,3*i))] for i in range(9)];pt=[[0]*L for L in S.C.LENGTHS]
    encoded=[codec(k,p,e) for p,e in zip(pt,events)]
    q=dict(key=k,events=events,pt=pt,S=[x['out'] for x in encoded],trace=[dict(guards=x['guards']) for x in encoded])
    chars=verify(q);H=[]
    for off in [-5,1,2,8]:
        lo=max(0,-off);hi=min(len(q['S'][1]),len(q['S'][2])-off);arrows={}
        for t in range(lo,hi):
            a,b=q['S'][1][t],q['S'][2][t+off]
            assert a not in arrows or arrows[a]==b;arrows[a]=b
        assert len(set(arrows.values()))==len(arrows)
        H.append(dict(i=1,j=2,offset=off,length=hi-lo,arrows=list(arrows.items())))
    z=S.coset(q['S'],H);assert z['status']==z['single83']=='UNRESOLVED'
    # Independently check actual negative maps by direct modulo83 equations.
    negative=next(q for q in qs if S.coset(q['S'],q['H']).get('single83')=='REFUTED_NECESSARY')
    chosen={}
    for h in negative['H']:
        if (h['i'],h['j'])==(1,2) and (h['offset'] not in chosen or h['length']>chosen[h['offset']]['length']):chosen[h['offset']]=h
    chosen=[chosen[k] for k in sorted(chosen)[:4]];equations=[];vertices=set()
    for i,a in enumerate(chosen):
        for x,v in a['arrows']:vertices.add(x)
        for b in chosen[:i]:
            for x,v in a['arrows']:
                for y,w in b['arrows']:
                    if v==w:equations.append((y,x,b['offset']-a['offset']))
    assigned={};contradiction=False
    for root in vertices:
        if root in assigned:continue
        assigned[root]=0;component={root};changed=True
        while changed:
            changed=False
            for x,y,d in equations:
                if x in component and y not in component:assigned[y]=(assigned[x]+d)%83;component.add(y);changed=True
                elif y in component and x not in component:assigned[x]=(assigned[y]-d)%83;component.add(x);changed=True
        if len({assigned[x] for x in component})<len(component):contradiction=True
        for x,y,d in equations:
            if x in component and (assigned[y]-assigned[x]-d)%83:contradiction=True
        phase={};label={}
        for h in chosen:
            for x,v in h['arrows']:
                if x not in component:continue
                at=(assigned[x]+h['offset'])%83
                if at in phase and phase[at]!=v:contradiction=True
                if v in label and label[v]!=at:contradiction=True
                phase[at]=v;label[v]=at
    assert contradiction
    return dict(physical_positive_characters=chars,positive=z,realizable_negative=dict(trial=negative['trial'],id=negative['id'],offsets=[h['offset'] for h in chosen],independent_mod83_contradiction=True),scope='Necessary coset constraints only; no completion and no Eye map access.')

def run():
    S.clock('independent audit before');S.checkfreeze();combined=[];plan_checks={}
    for name in ['rehearsal','pilot','main']:
        qs=S.rows(S.G/name/'packets.jsonl');combined.extend(qs);plan_checks[name]=plans(qs)
    control=coset_controls(combined)
    S.dump(S.D/'INDEPENDENT_AUDIT.json',dict(status='PASS',stages=plan_checks,coset=control,all_statistics_and_primary_definitions_unchanged=True))
    S.clock('independent audit checkpoint')
    S.clock('empty-directory replay before');selected=json.loads((S.D/'PILOT.json').read_text())['selected'];q,s,t,a=S.stage('main',461100000,32,['B0']+selected,S.G/'main_replay')
    compare={}
    for name in ['jobs.json','packets.jsonl','scores.jsonl']:
        compare[name]=(S.G/'main'/name).read_bytes()==(S.G/'main_replay'/name).read_bytes();assert compare[name]
    summary=S.aggregate(s,['B0']+selected);assert summary==json.loads((S.D/'MAIN.json').read_text())
    S.export(S.G/'main_replay',summary,'MAIN_replay');assert S.report_text(summary,'MAIN')==(S.D/'MAIN.md').read_text()
    S.dump(S.D/'REPLAY.json',dict(status='PASS',main_byte_identical=compare,aggregate_identical=True,prose_identical=True,audit=a,all_original_keys_replayed=True,all_nulls_rechecked=True))
    S.clock('empty-directory replay checkpoint');S.checkfreeze()

if __name__=='__main__':run()
