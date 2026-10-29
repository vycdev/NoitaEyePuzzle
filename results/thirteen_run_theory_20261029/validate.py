"""Step213 separate scatter/regex audit. Saved inputs are exactly ACCESS-listed."""
import study as T
from study import *
import re

def scatter(k,word):
    pos=list(inv(k['deck']));ui=[inv(u) for u in k['actions']];hist=[];prev=None
    states=[];readers=[];guards=[];out=[]
    for a in word:
        r=k['read'][:]
        if k.get('id')=='TS4':
            for old in hist:r=[k['fast'][old][p] for p in r]
        active=prev is not None and pos[prev] in r
        if active:
            assert k.get('id')=='TS4'
            old=pos[prev];new=next(v for v in range(len(pos)) if v not in r)
            other=pos.index(new);pos[prev],pos[other]=new,old
        out.append(pos.index(r[a]));states.append(tuple(pos));readers.append(r[a]);guards.append(active)
        pos=[ui[a][v] for v in pos];hist=(hist+[a])[-4:];prev=out[-1]
    return dict(S=out,pos=states,r=readers,guard=guards)

def audit_census():
    clock('independent_saved_validation_before')
    records=list(csv.DictReader((OUT/'RUN_RELATIONS.csv').open()));by=collections.defaultdict(list)
    for row in records:by[row['cohort'],int(row['trial'])].append(row)
    chars=ticks=rowschecked=0;pathrows=[];totals=collections.Counter()
    for spec in sources():
        for q in packets(spec):
            tr=[scatter(q['key'],w) for w in q['pt']]
            assert [x['S'] for x in tr]==q['S'];chars+=sum(map(len,q['S']))
            measured=set()
            for i,j in it.combinations(range(9),2):
                x=q['S'][i];y=q['S'][j];d=lcp(x,y)
                if not 0<d<min(len(x),len(y)):continue
                for mode,h in (('lag64',64),('full_body',None)):
                    end=min(len(x),len(y),d+65) if h else min(len(x),len(y))
                    word=''.join('1' if x[t]==y[t] else '0' for t in range(d+1,end))
                    for m in re.finditer('1{8,}',word):measured.add((mode,i,j,d+1+m.start(),len(m[0])))
            stored={(r['mode'],int(r['i']),int(r['j']),int(r['start']),int(r['length'])) for r in by[spec['name'],q['trial']]}
            assert measured==stored
            for row in by[spec['name'],q['trial']]:
                i,j,s,n=map(int,[row['i'],row['j'],row['start'],row['length']]);e=s+n;L=tr[i];R=tr[j]
                source_same=q['pt'][i][s:e]==q['pt'][j][s:e]
                frame_same=all(L['r'][t]==R['r'][t] for t in range(s,e))
                guarded=any(L['guard'][t] or R['guard'][t] for t in range(s,e))
                equalstates=[L['pos'][t]==R['pos'][t] for t in range(s,e)]
                if source_same and frame_same and not guarded and all(equalstates):rel='R2'
                elif source_same and frame_same and not guarded and not any(equalstates):rel='R3'
                elif not source_same and not guarded:rel='R4'
                else:rel='R5'
                assert rel==row['relation']
                support=[sum(a!=b for a,b in zip(L['pos'][t],R['pos'][t])) for t in range(s,e)]
                assert [support[0],min(support),max(support)]==[int(row[k]) for k in ('support_start','support_min','support_max')]
                if rel=='R3':
                    dleft=inv(L['pos'][s]);dright=inv(R['pos'][s]);K={v for v in range(83) if dleft[v]!=dright[v]};P=tuple(range(83));visited=[]
                    for t in range(s,e):
                        visited.append(P[L['r'][t]]);P=comp(P,q['key']['actions'][q['pt'][i][t]])
                    assert not K.intersection(visited)
                    h=len(set(visited));k=len(K);num=math.comb(83-h,k);den=math.comb(83,k)
                    pathrows.append(dict(cohort=spec['name'],trial=q['trial'],mode=row['mode'],i=i,j=j,start=s,length=n,k=k,h=h,uniform_support_bits=-math.log2(num/den)))
                ticks+=n;rowschecked+=1;totals[rel]+=1
        clock('independent_saved_checkpoint_'+spec['name'])
    writecsv('PATH_DETAILS.csv',pathrows)
    return dict(status='PASS',packets=1408,characters=chars,rows=rowschecked,ticks=ticks,relations=dict(totals),path_details=len(pathrows),method='Independent label-location scatter, regex maximal runs, support via unequal label positions, physical transported-reader avoidance. No original trace/classifier calls.')

def audit_pilot(name='pilot'):
    import pilot as P
    clock('independent_pilot_validation_before')
    qs=list(map(json.loads,(GEN/(name+'_packets.jsonl')).open()));ss={s['uid']:s for s in map(json.loads,(GEN/(name+'_scores.jsonl')).open())};chars=0
    for q in qs:
        traces=[scatter(q['key'],w) for w in q['pt']];assert [x['S'] for x in traces]==q['S'];chars+=sum(map(len,q['S']))
        s=ss[q['uid']];tail=[v for a,n in zip(q['S'],(24,24,24,5,9,5,20,20,20)) for v in a[n:]]
        c=collections.Counter(tail);b=83*sum(v*v for v in c.values())/len(tail)-len(tail)
        assert abs(b-s['b'])<1e-10
        key=(q['law'],q['trial']);source=[x for x in qs if (x['law'],x['trial'])==key]
        assert all(x['pt']==q['pt'] for x in source)
    # A separate exact binomial-tail calculation, no advancement() reuse.
    result=read(OUT/('PILOT.json' if name=='pilot' else 'PILOT_REHEARSAL_RESULT.json'))
    for test in result['tests']:
        law=test['law'];Q={s['trial']:s for s in ss.values() if s['law']==law and s['id']=='Q4' and not s['control']};B={s['trial']:s for s in ss.values() if s['law']==law and s['id']=='TB3' and not s['control']}
        ds=[int(Q[t]['run13'])-int(B[t]['run13']) for t in Q];m=sum(d!=0 for d in ds);w=sum(d==1 for d in ds)
        # enumerate fair discordant signs using Pascal polynomial coefficients.
        poly=[1]
        for _ in range(m):poly=[(poly[k] if k<len(poly) else 0)+(poly[k-1] if k else 0) for k in range(len(poly)+1)]
        pv=sum(poly[w:])/2**m if m else 1.
        assert pv==test['p']
    # Reconstruct selected fresh packets from the sealed source/seed recipe.
    saved={q['trial']:q for q in packets(sources()[0])};replayed=0
    trialset=sorted({q['trial'] for q in qs})
    selected=[trialset[j] for j in (0,1,15,31)] if name=='pilot' else trialset
    for trial in selected:
        original=next(x for x in qs if x['trial']==trial);q=saved[original['source_trial']]
        base=P.key(trial,len(q['key']['read']));Q=P.qkey(base,trial)
        for law in P.LAWS:
            for k in (base,Q):
                for control in (False,True):
                    new=P.packet(q,law,k,control,trial);old=next(x for x in qs if x['uid']==new['uid'])
                    assert json.dumps(new,sort_keys=True)==json.dumps(old,sort_keys=True);replayed+=1
    # Rehearsal replay of the canonical detector against original producer hits.
    fixtures=[]
    for spec in sources():
        q=next(packets(spec));q=dict(q,uid=spec['name']);fixtures.append(q)
    H=P.detect_packets(name+'_audit_saved',fixtures)
    for q in fixtures:assert H[q['uid']]==q['H'],('canonical detector disagreement',q['uid'])
    return dict(status='PASS',packets=len(qs),characters=chars,independent_scatter=True,independent_b=True,matched_inputs_equal=True,paired_binary_tests=True,seed_replayed_packets=replayed,original_detector_packet_replays=len(fixtures))

def main():
    saved=read(OUT/'VALIDATION_SAVED.json');assert saved['validator']==pin(Path(__file__))
    fresh=audit_pilot();dump('VALIDATION.json',dict(status='PASS',saved=saved,pilot=fresh))
    clock('independent_validation_checkpoint_PASS')

def rehearse():
    saved=audit_census();fresh=audit_pilot('rehearsal')
    dump('VALIDATION_SAVED.json',dict(saved,validator=pin(Path(__file__))))
    dump('VALIDATION_REHEARSAL.json',dict(status='PASS',saved=saved,pilot=fresh))
    clock('independent_validator_rehearsal_checkpoint_PASS')

if __name__=='__main__':globals()[sys.argv[1] if len(sys.argv)>1 else 'main']()
