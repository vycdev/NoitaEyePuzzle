"""Independent site/label replay and exhaustive S2 provenance accounting.

Action tables come from Step229's independent Python key constructor, not the
producer's JS codec. New gather and independent label-location scatter paths
cross-check every state and saved ciphertext byte.
"""
from common import *
import csv
from collections import Counter
import numpy as np
sys.path.insert(0,str(OLD))
from physical import Machine

def provenance(q):
    p=[[None for _ in s] for s in q['pt']]
    be=[[False for _ in s] for s in q['pt']]
    overwritten=[[False for _ in s] for s in q['pt']]
    expected=[[None for _ in s] for s in q['pt']]
    for e in q['baseline_events']:
        for k,a in enumerate(e['tokens']):
            t=e['at']+k;i=e['body']
            p[i][t]=(e.get('phrase',0),e['source']+k)
            expected[i][t]=a
    for e in q['edits']:
        for i in e['members']:
            for k in range(e['L']):
                t=e['at']+k
                overwritten[i][t]|=p[i][t] is not None
                be[i][t]=True;p[i][t]=None;expected[i][t]=e['tokens'][k]
    for i,s in enumerate(q['pt']):
        for t,a in enumerate(s):
            if expected[i][t] is not None:assert a==expected[i][t],('source replay',i,t)
    if 'copy' in q:assert sum(x is not None for s in p for x in s)==q['copy']['copied_tokens']
    return p,be,overwritten

def copy_class(a,b):
    if a is not None and b is not None:return 'copied_aligned' if a==b else 'copied_misaligned'
    return 'one_copied' if (a is None)!=(b is None) else 'background'

def simulate(q):
    k=q['key'];n=len(k['deck']);A=len(k['read']);pi=k.get('pi',list(range(A)))
    m=Machine(k);bank=np.array(k['read']);traces=[];replayed=[];steps=0
    for i,seq in enumerate(q['pt']):
        deck=np.array(k['deck'],dtype=np.int16);loc=np.argsort(deck);h=[A]*k.get('H',0)
        ds=[];hs=[];us=[];rs=[];cs=[]
        for t,a in enumerate(seq):
            p=pi[a];r=int(bank[p]);c=int(deck[r]);U=np.array(m.action(h,p),dtype=np.int16)
            ds.append(deck.copy());hs.append(tuple(h));us.append(U);rs.append(r);cs.append(c)
            # Decode the SAVED ciphertext using the independent scatter state.
            if 'S' in q:
                saved=q['S'][i][t]
                decoded=next((aa for aa in range(A) if bank[pi[aa]]==loc[saved]),None)
                assert decoded==a and int(np.flatnonzero(loc==r)[0])==saved,('scatter replay',i,t)
            inv=np.argsort(U);loc=inv[loc];deck=deck[U]
            assert np.array_equal(deck,np.argsort(loc)),('state replay',i,t)
            if h:h=h[1:]+[p]
            steps+=1
        traces.append(dict(deck=np.array(ds),h=hs,U=np.array(us),read=rs))
        replayed.append(cs)
    if 'S' in q:assert bytes(x for s in replayed for x in s)==bytes(x for s in q['S'] for x in s)
    return traces,replayed,steps

def relation(x,y,ri,rj):
    # Delta = D_i^{-1} D_j maps a site in j to its equal-label site in i.
    delta=np.argsort(x['deck'])[y['deck']]
    fixed=int(np.count_nonzero(delta==np.arange(len(delta))))
    eq=int(x['deck'][ri])==int(y['deck'][rj])
    assert eq==(int(delta[rj])==ri)
    if not eq:return None,fixed,delta
    if np.array_equal(x['deck'],y['deck']) and x['h']==y['h']:rel='R2'
    elif ri==rj:
        assert delta[rj]==rj
        rel='R3'
    else:
        assert delta[rj]!=rj
        rel='chance'
    return rel,fixed,delta

def point(tr,t):return dict(deck=tr['deck'][t],h=tr['h'][t])

def copied_spans(q,tr,p,be,overwritten):
    spans=[];n=len(q['key']['deck'])
    for i in range(len(p)):
        for j in range(i+1,len(p)):
            lookup={}
            for v,a in enumerate(p[j]):
                if a is not None:lookup.setdefault(a,[]).append(v)
            for u,a in enumerate(p[i]):
                if a is None:continue
                for v in lookup.get(a,[]):
                    if u and v and p[i][u-1] is not None and p[i][u-1]==p[j][v-1] and p[i][u-1][1]+1==a[1]:continue
                    L=1
                    while u+L<len(p[i]) and v+L<len(p[j]) and p[i][u+L] is not None and p[i][u+L]==p[j][v+L] and p[i][u+L][0]==a[0] and p[i][u+L][1]==a[1]+L:L+=1
                    disturbed=[];fixed_bank=[];synced=[];returns=[];common=[]
                    for z in range(L):
                        x=tr[i]['deck'][u+z];y=tr[j]['deck'][v+z]
                        disturbed.append(int(np.count_nonzero(x!=y)))
                        fixed_bank.append(int(sum(x[r]==y[r] for r in q['key']['read'])))
                        synced.append(tr[i]['h'][u+z]==tr[j]['h'][v+z])
                        returns.append(int(x[tr[i]['read'][u+z]])==int(y[tr[j]['read'][v+z]]))
                        common.append(bool(np.array_equal(tr[i]['U'][u+z],tr[j]['U'][v+z])))
                    # A common action conjugates Delta, preserving fixed-site count.
                    for z in range(L-1):
                        if common[z]:assert disturbed[z+1]==disturbed[z]
                    spans.append(dict(i=i,j=j,u=u,v=v,length=L,offset=v-u,source=a,
                                      disturbed=disturbed,fixed_read_bank=fixed_bank,contexts_equal=synced,
                                      common_action=common,returns=returns,entry_disturbed=disturbed[0],
                                      entry_fixed_fraction=(n-disturbed[0])/n))
    return spans

def classify(q,keep_events=True):
    tr,S,steps=simulate(q);p,be,overwritten=provenance(q);n=len(q['key']['deck'])
    counts=Counter();early=Counter();last=Counter();events=[];eligible=[];pair_rows=[]
    for i in range(len(S)):
        for j in range(i+1,len(S)):
            end=min(len(S[i]),len(S[j]));d=next((t for t in range(end) if S[i][t]!=S[j][t]),end)
            if not 0<d<end:continue
            hit=[]
            for t in range(d+1,min(end,d+33)):
                rel,fixed,delta=relation(point(tr[i],t),point(tr[j],t),tr[i]['read'][t],tr[j]['read'][t])
                cc=copy_class(p[i][t],p[j][t]);lag=t-d
                row=dict(i=i,j=j,t=t,lag=lag,copy=cc,relation=rel,fixed=fixed,disturbed=n-fixed,
                         same_letter=q['pt'][i][t]==q['pt'][j][t],same_read=tr[i]['read'][t]==tr[j]['read'][t],
                         same_context=tr[i]['h'][t]==tr[j]['h'][t],be_i=be[i][t],be_j=be[j][t],
                         be_overwrote_copy_i=overwritten[i][t],be_overwrote_copy_j=overwritten[j][t])
                eligible.append(row)
                if rel:
                    tag=rel+'|'+cc;counts[tag]+=1
                    if lag<=8:early[tag]+=1
                    if lag>=29:last[tag]+=1
                    hit.append(row)
                    if keep_events:events.append(row)
            assert len(hit)==sum(S[i][t]==S[j][t] for t in range(d+1,min(end,d+33)))
            # Off-opening b expands into equal-label unordered token pairs.
            # Partition same-clock pairs by R2/R3/chance and provenance too.
            pair_rows.append(dict(i=i,j=j,divergence=d,S2=len(hit)))
    total=sum(counts.values());e8=sum(early.values())/total if total else None
    if 'values' in q:
        assert total==q['values']['S2'],(q['id'],q['trial'],total,q['values']['S2'])
        assert sum(r['count'] for r in q['values']['rows'])==total
        for old,new in zip(q['values']['rows'],pair_rows):
            assert (old['i'],old['j'],old['divergence'],old['count'])==(new['i'],new['j'],new['divergence'],new['S2'])
    bcounts=Counter();bcount=0;N=sum(len(s)-OPEN[i] for i,s in enumerate(S)) if len(S)==9 else sum(map(len,S))
    opens=OPEN if len(S)==9 else [0]*len(S)
    positions=[(i,t,c) for i,s in enumerate(S) for t,c in enumerate(s) if t>=opens[i]]
    bylabel={}
    for i,t,c in positions:bylabel.setdefault(c,[]).append((i,t))
    for locs in bylabel.values():
        for z,(i,t) in enumerate(locs):
            for j,u in locs[z+1:]:
                rel,_,_=relation(point(tr[i],t),point(tr[j],u),tr[i]['read'][t],tr[j]['read'][u])
                assert rel
                cc=copy_class(p[i][t],p[j][u]);bcounts[rel+'|'+cc]+=1;bcount+=1
    b=n-N+2*n*bcount/N
    if 'values' in q:assert abs(b-q['values']['b'])<1e-9
    spans=copied_spans(q,tr,p,be,overwritten)
    out=dict(id=q['id'],trial=q['trial'],control=q.get('control',False),source_level=q.get('source_level','fixture'),
             mechanism=q.get('mechanism','fixture'),language=q.get('language'),S2=total,E8=e8,b=b,
             counts=dict(counts),early=dict(early),last_eighth=dict(last),b_pairs=dict(bcounts),
             b_scale=2*n/N,b_baseline=n-N,b_pair_total=bcount,physical_characters=steps,
             eligible=eligible,events=events,spans=spans,
             be_tokens=sum(sum(s) for s in be),be_overwritten_copies=sum(sum(s) for s in overwritten))
    assert sum(out['counts'].values())==total
    return out

def fixtures():
    # Full legal tiny reset packets: the first letter differs, then returns.
    # U0=U1 yields exact mergers; U1=U0 with sites4/5 swapped yields R3s.
    n=7;U=[(x+2)%n for x in range(n)];V=U.copy();V[4],V[5]=V[5],V[4]
    def packet(name,actions,pt,events=None,edits=None):
        # A common leading token makes divergence strictly positive, as in
        # historical S2. At divergence zero the historical statistic excludes
        # the pair entirely; that is separately checked below.
        q=dict(id=name,trial=239000000,pt=[[0]+s for s in pt],key=dict(id='TB3',deck=list(range(n)),read=[0,1],actions=actions,H=0),
               baseline_events=[{**e,'at':e['at']+1} for e in events or []],
               edits=[{**e,'at':e['at']+1} for e in edits or []])
        q['S']=simulate(q)[1];return q
    r2=packet('known_R2',[U,U],[[0,0,1,0],[1,0,1,0]])
    assert r2['S']==[[0,2,4,0,1],[0,3,4,0,1]]
    r3=packet('known_R3',[U,V],[[0,0,1,0],[1,0,1,0]])
    assert r3['S']==[[0,2,4,0,1],[0,3,4,0,2]]
    # At t1, different readers meet through Delta(1)=0; Delta also has fixed
    # sites elsewhere. This is chance-at-the-read, not global derangement.
    W=U.copy();W[0],W[1]=W[1],W[0]
    ch=packet('known_chance',[U,W],[[0,0],[1,1]])
    assert ch['S']==[[0,2,4],[0,3,4]]
    # Provenance fixture: last write wins, alignment means same source token.
    q=packet('known_copy',[U,U],[[0,1,0,1,0],[1,1,0,1,0]],
             [dict(body=0,at=1,source=100,tokens=[1,0,1,0]),dict(body=1,at=1,source=100,tokens=[1,0,1,0])],
             [dict(members=[1],at=3,L=1,tokens=[1])])
    z=classify(q);assert z['counts']=={'R2|copied_aligned':3,'R2|one_copied':1}
    assert z['be_overwritten_copies']==1 and z['be_tokens']==1
    assert sorted((s['u'],s['v'],s['length']) for s in z['spans'])==[(2,2,2),(5,5,1)]
    assert copy_class((0,100),(0,101))=='copied_misaligned'
    assert copy_class(None,None)=='background'
    assert classify(r2)['counts']=={'R2|background':3}
    assert classify(r3)['counts']=={'R3|background':2}
    assert classify(ch)['counts']=={'chance|background':1}
    mis=packet('known_misaligned',[U,U],[[0,1,0,1,0],[1,1,0,1,0]],
               [dict(body=0,at=1,source=100,tokens=[1,0,1,0]),dict(body=1,at=1,source=102,tokens=[1,0,1,0])])
    assert classify(mis)['counts']=={'R2|copied_misaligned':4}
    # Same deck but unequal context is not a complete-state merger.
    x=dict(deck=np.arange(7),h=(0,));y=dict(deck=np.arange(7),h=(1,))
    assert relation(x,y,0,0)[:2]==('R3',7)
    return dict(status='PASS',legal_tiny_packets=5,known_return_labels=14,copy_spans=2,
                all_four_copy_classes=True,BE3_overwrite_last_write=True,unequal_context_not_R2=True,
                chance_does_not_require_global_derangement=True,packets=[r2,r3,ch,q,mis],
                preparation_corrections=['Before any TB3 class count or protocol seal, direct U/V composition corrected the R3 hand-output expectation; two expected R3 returns unchanged.',
                'Added the fixture trial field and common leading token: historical S2 excludes divergence-zero pairs. No saved-data classification was regraded.'])

def tb3_rehearsal():
    initialize();clock('Stage1 before planted fixture and TB3-only rehearsal')
    f=fixtures();save('FIXTURES.json',f)
    # Historical aggregate S2 is known from task229; new class counts are only
    # computed for TB3 until the directional protocol has been hashed.
    qs=[q for q in packets('TB3') if not q['control'] and q['source_level']=='S0']
    zs=[classify(q) for q in qs]
    with (GEN/'tb3_rehearsal.jsonl').open('w') as h:
        for z in zs:h.write(json.dumps(z)+'\n')
    save('TB3_REHEARSAL.json',dict(status='PASS',packets=len(zs),physical_characters=sum(z['physical_characters'] for z in zs),
         S2=dist([z['S2'] for z in zs]),counts={r+'|'+c:dist([z['counts'].get(r+'|'+c,0) for z in zs]) for r in RELATIONS for c in COPY_CLASSES}))
    clock('Stage1 TB3-only rehearsal checkpoint; DP2/GX class counts unopened')

def all_packets():
    initialize();clock('Stage1 before full independent attribution gate')
    protocol=(OUT/'PROTOCOL.json').read_bytes();assert sha(protocol)==(OUT/'PROTOCOL.sha256').read_text().split()[0]
    want=json.loads((OLD/'GENERATED_MANIFEST.json').read_text())
    for name in ['pilot_packets.jsonl','pilot_scores.jsonl']:
        got=pin(OLD/'generated'/name)
        expected=next(x for x in want['files'] if Path(x['path'])==OLD/'generated'/name)
        assert all(got[k]==expected[k] for k in ['bytes','sha256'])
    receipts=[];total=0
    with (GEN/'attributions.jsonl').open('w') as f:
        for q in packets():
            z=classify(q);f.write(json.dumps(z,separators=(',',':'))+'\n');total+=z['physical_characters']
            receipts.append({k:z[k] for k in ['id','trial','control','S2','E8','b','physical_characters']})
            if len(receipts)%32==0:print(json.dumps(dict(checked=len(receipts))),flush=True)
    assert len(receipts)==384
    save('STAGE1_VALIDATION.json',dict(status='PASS',study_packets=192,matched_null_packets=192,
         exact_S2_partitions=384,physical_characters=total,byte_exact_ciphertext_replays=384,
         independent_scatter_decodes=384,all_b_pair_expansions=384,fixtures='FIXTURES.json',
         input_pins=[pin(PACKETS),pin(OLD/'generated/pilot_scores.jsonl')],receipts=receipts))
    clock('Stage1 full gate PASS checkpoint')

if __name__=='__main__':
    if sys.argv[1]=='rehearsal':tb3_rehearsal()
    elif sys.argv[1]=='all':all_packets()
    else:raise ValueError(sys.argv[1])
