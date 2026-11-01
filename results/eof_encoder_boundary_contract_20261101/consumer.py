"""Final independent consumer: parse the FULL report before checking evidence.

Does not call either encoder, decoder, make_pair, flags or decision reducer.
Only frozen source recipes, canonical serialization and cost schema are shared.
"""
import json, re, math
from model import domain, canonical, costs, digest

def require(x,why):
    if not x:raise ValueError(why)

def consume(out,mini=False,named=False):
    # This is the first evidence read: all faults must traverse the real parser.
    raw=(out/'REPORT.md').read_text()
    m=re.fullmatch(r'# EOF encoder contract — full report\n\n```json\n(.*)```\n',raw,re.S)
    require(m is not None,'report parser: complete framing')
    obj=json.loads(m.group(1))
    require(obj['schema']==835,'report schema')
    require(obj['coverage']==dict(exact=True,capped=0,missing=0),'capped/missing called exact')
    gs=domain(mini,named);expected_rows=[];expected_pairs=[]
    by={r['id']:r for r in obj['rows']}
    require(len(by)==len(obj['rows']),'duplicate row')
    inverse_states={}
    for g in gs:
        n,A=g['N'],g['A'];start=list(range(n)) if g['naming']=='identity' else list(reversed(range(n)))
        require(obj['costs'][f'{n}:{A}']==costs(n,A),'initial deck/action/naming/anticipatory boundary cost')
        # Independent direct integer slot formula, no physical pull/product calls.
        act=[];invact=[]
        for a in range(A):
            u=[]
            for s in range(n):
                t=s
                if a!=0:
                    if s==a:t=(a+1)%A
                    elif s==(a+1)%A:t=a
                u.append((t+n//2)%n)
            inv=[0]*n
            for s,t in enumerate(u):inv[t]=s
            act.append(u);invact.append(inv)
        require(all(act[a][b]>=A for a in range(A) for b in range(A)),'reader cage separation')
        for law in ['B','E']:
            for idx,w in enumerate(g['words']):
                rid=f"{g['id']}:{law}:{idx}";expected_rows.append(rid);require(rid in by,'missing row')
                r=by[rid];l=len(w)
                require([r[k] for k in ['group','law','N','A','naming','source']]==[g['id'],law,n,A,g['naming'],w],'source/key/recipe changed')
                ds=r['states'];c=r['wire']
                require(len(ds)==l+1 and len(c)==l,'physical boundary counted as output / wrong length')
                iv=[]
                for d in ds:
                    require(sorted(d)==list(range(n)),'full deck must be a permutation')
                    inv=[0]*n
                    for s,z in enumerate(d):inv[z]=s
                    iv.append(inv)
                inverse_states[rid]=iv
                require(ds[0 if law=='B' else l]==start,'declared external reset')
                for i,a in enumerate(w):
                    before,after=(ds[i],ds[i+1]) if law=='B' else (ds[i+1],ds[i])
                    require(c[i]==before[a],'physical emit-before-update / reversal equation')
                    require(all(after[s]==before[act[a][s]] for s in range(n)),'physical pull equation')
                require(all(c[i]!=c[i+1] for i in range(l-1)),'no doubles')
                # Decode with only current legal reader images; state update is direct.
                d=start[:];decoded=[]
                for z in (c if law=='B' else c[::-1]):
                    readers={d[a]:a for a in range(A)}
                    require(z in readers,'inverse outside reader cage')
                    a=readers[z];decoded.append(a);d=[d[act[a][s]] for s in range(n)]
                if law=='E':decoded.reverse()
                require(decoded==w and r['inverse']==decoded,'independent inverse')
                require(r['reencrypted']==c,'physical re-encryption')
                require(r['verdict']==dict(physical_emit=True,inverse=True,reencryption=True,forward_boundary=True),'production inverse/physical/boundary verdict')
                if law=='E':
                    f=ds[0][:];forward=[]
                    for a in w:
                        f=[f[invact[a][s]] for s in range(n)];forward.append(f[a])
                    require(forward==c==r['forward_wire'] and f==start==r['forward_terminal'],'source-dependent inverse/pre-update forward boundary')
                else:require(r['forward_wire']==c and r['forward_terminal']==ds[-1],'B forward representation')
            expected_pairs += [(g,law,i,j) for i,j in g['pairs']]
    require([r['id'] for r in obj['rows']]==expected_rows,'complete row order')
    require(len(obj['pairs'])==len(expected_pairs),'complete ordered pair count / zero / no-change omitted')
    sums={law:dict(rows=sum(r['law']==law for r in obj['rows']),pairs=0,blocks=0,block_symbols=0,
                   nonliteral_common_prefixes=0,nonliteral_common_suffixes=0,nonliteral_copied_blocks=0,
                   empty_pairs=0,no_change_pairs=0) for law in ['B','E']}
    for p,(g,law,i,j) in zip(obj['pairs'],expected_pairs):
        rid=f"{g['id']}:{law}:{i}";sid=f"{g['id']}:{law}:{j}";x=g['words'][i];y=g['words'][j];l=len(x)
        require([p['id'],p['group'],p['law'],p['left'],p['right']]==[f"{g['id']}:{law}:{i}:{j}",g['id'],law,rid,sid],'ordered pair identity')
        require(p['boundary_grid']==[l+1,l+1] and p['correspondence']=='right_state[inverse(left_state)[label]]; complete N-label map','full-deck correspondence schema')
        rx,ry=by[rid],by[sid];cx,cy=rx['wire'],ry['wire'];cp=cs=0
        while cp<l and x[cp]==y[cp]:cp+=1
        while cs<l and x[-1-cs]==y[-1-cs]:cs+=1
        for kind,kmax,xx,yy in [('prefix',cp,cx,cy),('suffix',cs,cx[::-1],cy[::-1])]:
            ll=[True];pp=[True];dx={};dy={};lit=part=True
            for k in range(kmax):
                a,b=xx[k],yy[k]
                if a not in dx:dx[a]=len(dx)
                if b not in dy:dy[b]=len(dy)
                lit=lit and a==b;part=part and dx[a]==dy[b];ll.append(lit);pp.append(part)
            require(p[f'common_{kind}_literals']==ll,'fitted relabelling promoted to literal header')
            require(p[f'common_{kind}_partitions']==pp and all(pp),'copied header partition')
            sums[law]['nonliteral_common_'+('prefixes' if kind=='prefix' else 'suffixes')]+=sum(not v for v in ll)
            if (law,kind) in [('B','prefix'),('E','suffix')]:require(all(ll),'causal/end-reset literal copy')
        # Generate every source-block identity independently, including k=0.
        expected=[]
        for s in range(l+1):
            for t in range(l+1):
                for k in range(min(l-s,l-t)+1):
                    if all(x[s+q]==y[t+q] for q in range(k)):expected.append((s,t,k))
        require(len(p['blocks'])==len(expected),'complete block catalogue')
        for b,(s,t,k) in zip(p['blocks'],expected):
            bi,bj=(s,t) if law=='B' else (s+k,t+k)
            require(b[:5]==[s,t,k,bi,bj],'copy boundary reference / all offsets')
            # Full decks already proven bijective; this is ONE complete label map.
            # The two full-deck references, including unused labels, define it.
            d_y=ry['states'][bj];inv_x=inverse_states[rid][bi];lit=True
            for q in range(k):
                z,zp=cx[s+q],cy[t+q]
                require(d_y[inv_x[z]]==zp,'single full-deck copied-block covariance')
                lit=lit and z==zp
            require(b[5:]==[lit,True],'literal versus partition copy verdict')
            sums[law]['nonliteral_copied_blocks']+=not lit
            sums[law]['block_symbols']+=k
        ss=sums[law];ss['pairs']+=1;ss['blocks']+=len(expected);ss['empty_pairs']+=not l;ss['no_change_pairs']+=i==j
    # Independent decision and the exact same-length intervention, no pilot fit.
    rr={(r['law'],tuple(r['source'])):r['wire'] for r in obj['rows'] if r['group']=='tiny7'}
    witness={law:[rr[(law,(0,0))],rr[(law,(0,1))]] for law in ['B','E']}
    require(witness['E']==([[3,0],[4,1]] if not named else [[3,6],[2,5]]),'actual suffix-intervention witness')
    require(witness['B'][0][0]==witness['B'][1][0],'matched forward B causal comparator')
    want=dict(status='EOF_ENCODER_CONTRACT_COMPLETE',novelty='ALIAS_SCOPED',exact=True,capped=0,
              source_dependent_boundary_charged=True,summary=sums,witness=witness,
              zero_Eye_input=True,recovered_bits=0,family_points=0)
    require(obj['decision']==want,'full independent decision / suppressed discrepancy')
    require(obj['errors']==[],'declared discrepancy')
    # Object/hash equality is checked only AFTER independent substantive consumer.
    require(json.loads((out/'OBJECT.json').read_text())==obj,'changed full report / object disagreement')
    require(json.loads((out/'DECISION.json').read_text())==want,'decision file')
    return dict(accepted=True,parser='full report first',decision_sha256=digest(canonical(want).encode()),
                rows=len(expected_rows),pairs=len(expected_pairs),blocks=sum(v['blocks'] for v in sums.values()))
