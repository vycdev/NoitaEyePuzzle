"""Independent physical card positions and independent S2 counts for saved plants."""
import collections,json,math,random,sys
import marathon9_run as M

def invert(p):
    result=[0]*len(p)
    for i,x in enumerate(p):result[x]=i
    return result

def physical_decode(k,body):
    ident,A=k['id'],k['A'];pos=invert(k['deck']);prev=-1;h=k.get('h',0);last=second=regime=tick=0
    stack=[];ring=[0]*7;phases=k.get('phases',[])[:];out=[];repairs=0
    for value in body:
        if ident in ['C3','BR','AT','CC','BX','RG','LC']:
            bank=[pos.index(site) for site in k['read']]
        else:
            order=k['order'][:];shift=h
            if ident=='CH8':order=[k['charts'][last][i] for i in order]
            elif ident=='CH9':shift+=7*last+11*second
            elif ident=='PS':
                for directive in stack:
                    cut=1+(directive*5)%82;order=order[cut:][::-1]+order[:cut]
            elif ident=='TA':shift+=math.floor(sum(amp*math.sin(2*math.pi*x/p) for amp,x,p in zip(k['amps'],phases,k['periods']))+.5)
            elif ident=='RB':shift+=ring[tick%7]+3*ring[(tick+3)%7]
            else:raise AssertionError(ident)
            raw=[k['L'][(i+shift)%83] for i in order];repairs+=prev in raw[:A]
            bank=[x for x in raw if x!=prev][:A]
        assert len(set(bank))==A and value in bank and value!=prev
        a=bank.index(value);out.append(a)
        if 'actions' in k or ident=='RG':
            u=k['actions'][a] if 'actions' in k else k['tables'][regime][a]
            inv=invert(u);pos=[inv[x] for x in pos]
            if ident=='RG' and a==A-1:regime^=1
        elif ident=='LC':
            inv=invert(k['S']);nextpos=[0]*83
            for face in range(83):nextpos[k['T'][a][face]]=inv[pos[face]]
            q=0
            while (nextpos[value]-q)%83 in k['read']:q+=1
            repairs+=q>0;pos=[(x-q)%83 for x in nextpos]
        else:
            h=(h+k['weights'][a])%83
            if ident=='PS':
                if a==A-1:
                    if stack:stack.pop()
                else:
                    stack.append(k['directives'][a]);stack=stack[-8:]
            if ident=='TA':phases=[(x+row[a])%p for x,row,p in zip(phases,k['incs'],k['periods'])]
            if ident=='RB':ring[tick%7]=(ring[(tick+6)%7]+k['taps'][a])%83;tick+=1
        second=last;last=a;prev=value
    return out,repairs

def s2(S):
    rows=[];historical=[]
    for i,left in enumerate(S):
        for j in range(i+1,len(S)):
            right=S[j];n=min(len(left),len(right));d=next((t for t in range(n) if left[t]!=right[t]),n)
            if d==n:continue
            end=min(n,d+25);historical.append(dict(i=i,j=j,divergence=d,start=d,end=end,count=sum(left[t]==right[t] for t in range(d,end))))
            if d==0:continue
            end=min(n,d+33);distances=[t-d for t in range(d+1,end) if left[t]==right[t]]
            rows.append(dict(i=i,j=j,divergence=d,start=d+1,end=end,count=len(distances),distances=distances))
    kept=[r for r in rows if (r['i'],r['j'])!=(0,1)]
    return dict(S2=sum(r['count'] for r in rows) if rows else None,drop_E1W1=sum(r['count'] for r in kept) if kept else None,historical25=sum(r['count'] for r in historical),opportunities25=sum(r['end']-r['start'] for r in historical),rows=rows,historical_rows=historical,opportunities32=sum(r['end']-r['start'] for r in rows),drop_opportunities32=sum(r['end']-r['start'] for r in kept))

def scalar_audit(S):
    def pearson(data,bins):
        c=collections.Counter(data);total=sum(c.values());return sum((c[x]-total/bins)**2/(total/bins) for x in range(bins))
    # Ordered-pair coding uses only the 83*82 off-diagonal cells.
    b=[x for i,s in enumerate(S) for x in s[M.C.OPEN[i]:]]
    pairs=[(x,y) for i,s in enumerate(S) for x,y in zip(s[M.C.OPEN[i]:],s[M.C.OPEN[i]+1:])]
    paircount=collections.Counter(pairs);total=len(pairs);expected=total/(83*82)
    tp=sum((paircount[x,y]-expected)**2/expected for x in range(83) for y in range(83) if x!=y)
    return dict(flatness=pearson([x for s in S for x in s],83),b=pearson(b,83),T_b=tp)

def run():
    M.verify();M.clock('validation before independent audits');allps=[];groups={}
    for label in ['pilot','main']:
        ps=M.rows(M.GEN/(label+'_packets.jsonl'));allps+=ps;by=collections.defaultdict(list)
        for p in ps:
            assert p['doubles']==0 and p['roundtrip_characters']==1027
            assert list(map(len,p['S']))==[98,102,117,101,136,123,118,119,113]
            assert all(0<=x<83 for s in p['S'] for x in s)
            assert all(x!=y for s in p['S'] for x,y in zip(s,s[1:]))
            assert p['values']['opportunities32']==1152 and p['values']['drop_opportunities32']==1120
            by[p['id']].append(p)
        for ident,q in by.items():
            counts=dict(collections.Counter(p['language'] for p in q));assert counts['en']==counts['fi']
            assert len(set(p['key_hash'] for p in q))==len(q)
            groups[label+'/'+ident]=dict(n=len(q),languages=counts,books=len(set(p['trial']%9 for p in q)))
        paired=collections.defaultdict(set)
        for p in ps:paired[p['trial']].add(p['source_hash'])
        assert all(len(v)==1 for v in paired.values())
    replay=json.loads((M.GEN/'validation_replays.json').read_text());physical=[]
    for q in replay:
        p,k=q['packet'],q['key'];total=0;repairs=0
        for body,plain in zip(p['S'],q['plaintext']):
            decoded,repaired=physical_decode(k,body);assert decoded==plain;total+=len(decoded);repairs+=repaired
        assert repairs==p['repairs']
        assert s2(p['S'])==p['values']
        physical.append(dict(id=p['id'],trial=p['trial'],characters=total,repairs=repairs,independent_position_decode=True,all_S2_fields_exact=True))
    rng=random.Random(95300000);chosen=rng.sample(allps,32);errs=[]
    for p in chosen:
        assert s2(p['S'])==p['values'];old=M.C.scalars(p['S'],p['H'])[0]
        z=scalar_audit(p['S']);err=max(abs(z[k]-old[k]) for k in z);assert err<1e-7,err;errs.append(err)
    M.save('VALIDATION.json',dict(packets=len(allps),roundtrip_characters=sum(p['roundtrip_characters'] for p in allps),doubles=0,all_source_pairing=True,cohorts=groups,independent_physical_packets=len(physical),independent_physical_characters=sum(p['characters'] for p in physical),physical=physical,independent_random_scalar_S2_packets=32,maximum_scalar_error=max(errs),seed_replay_packets=len(replay),all_historical_pins_preserved=True,raw_Eye_reads=0,readable_Eye_plaintext=False,gate_credit=0))
    M.clock('validation complete checkpoint')
if __name__=='__main__':run()
