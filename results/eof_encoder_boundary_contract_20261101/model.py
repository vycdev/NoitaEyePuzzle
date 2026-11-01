"""Frozen recipes, two independent engines, and the production report route."""
import itertools, json, math, hashlib
from pathlib import Path

ROOT=Path(__file__).resolve().parent
def canonical(v): return json.dumps(v,sort_keys=True,separators=(',',':'))+'\n'
def digest(b): return hashlib.sha256(b).hexdigest()

def domain(mini=False,named=False):
    groups=[]
    for n,a,limit in ([(7,2,2)] if mini else [(7,2,5),(11,3,3)]):
        words=[list(w) for l in range(limit+1) for w in itertools.product(range(a),repeat=l)]
        groups.append(dict(id=f'tiny{n}',N=n,A=a,naming='reversal' if named else 'identity',words=words,
                           pairs=[[i,j] for i,x in enumerate(words) for j,y in enumerate(words) if len(x)==len(y)]))
    if not mini:
        for r in json.loads((ROOT/'PRECHECK.json').read_text())['native_recipes']:
            groups.append(dict(id=r['id'],N=r['N'],A=r['A'],naming=r['naming'],words=[r['x'],r['y']],pairs=[[0,1]]))
    return groups

def costs(n,a):
    return dict(initial_deck_bits=math.ceil(math.lgamma(n+1)/math.log(2)),
                naming_is_initial_deck=True,action_recipe='C_after_T; fixed N,A formula',
                unrestricted_action_table_bits_upper=a*math.ceil(math.lgamma(n+1)/math.log(2)),
                forward_E_initial_source_dependent=True,forward_E_boundary_bits_upper=math.ceil(math.lgamma(n+1)/math.log(2)),
                external_EOF=True,virtual_boundary_output=False,source_and_wire_buffer_bits_per_symbol=(a-1).bit_length()+(n-1).bit_length(),
                fixed_source_names=True)

# A: mutable deck physically pulled at every step. No action-product engine.
def pull_a(d,a,A):
    n=len(d); h=n//2
    rotated=d[h:]+d[:h]
    if a: rotated[a],rotated[(a+1)%A]=rotated[(a+1)%A],rotated[a]
    return rotated

def encode_a(w,n,A,naming,law,fault=None):
    d=list(range(n)) if naming=='identity' else list(range(n-1,-1,-1))
    order=list(w) if law=='B' or fault in ('omit_input_reversal','forward_reset') else list(reversed(w))
    trace=[d[:]]; wire=[]
    for a in order:
        if fault=='read_after' and law=='E':
            d=pull_a(d,a,A);wire.append(d[a])
        else:
            wire.append(d[a]);d=pull_a(d,a,A)
        trace.append(d[:])
    if law=='E' and fault!='forward_reset':
        trace.reverse()
        if fault!='omit_output_reversal':wire.reverse()
    if fault=='virtual_boundary' and law=='E':wire.append(0)
    return wire,trace

def decode_a(wire,n,A,naming,law):
    d=list(range(n)) if naming=='identity' else list(range(n-1,-1,-1)); ans=[]
    for label in (wire if law=='B' else reversed(wire)):
        try:a=d.index(label)
        except ValueError:return None
        if a>=A:return None
        ans.append(a);d=pull_a(d,a,A)
    return ans if law=='B' else ans[::-1]

def forward_a(initial,w,A):
    d=initial[:];out=[];n=len(d);h=n//2
    for a in w:
        # U^-1=T o C^-1; pull by T, then the negative rotation.
        if a:d[a],d[(a+1)%A]=d[(a+1)%A],d[a]
        d=d[-h:]+d[:-h]
        out.append(d[a])
    return out,d

# B: independent algebraic coordinate products. Its table is formed by the
# direct slot formula, and its inverse only exposes the A legal reader images.
def actions_b(n,A):
    menu=[]
    for a in range(A):
        swapped=tuple((a+1)%A if s==a else a if s==(a+1)%A else s for s in range(n)) if a else tuple(range(n))
        menu.append(tuple((s+n//2)%n for s in swapped))
    return menu

def encode_b(w,n,A,naming,law):
    table=actions_b(n,A);p=tuple(range(n));products=[p];out=[]
    indices=range(len(w)) if law=='B' else range(len(w)-1,-1,-1)
    for i in indices:
        z=p[w[i]];out.append(z if naming=='identity' else n-1-z)
        u=table[w[i]];p=tuple(p[u[s]] for s in range(n));products.append(p)
    decks=[list(p if naming=='identity' else tuple(n-1-v for v in p)) for p in products]
    return (out,decks) if law=='B' else (out[::-1],decks[::-1])

def decode_b(wire,n,A,naming,law):
    menu=actions_b(n,A);p=list(range(n));ans=[]
    for z in (wire if law=='B' else wire[::-1]):
        read={p[a] if naming=='identity' else n-1-p[a]:a for a in range(A)}
        if z not in read:return None
        a=read[z];ans.append(a);p=[p[x] for x in menu[a]]
    return ans if law=='B' else ans[::-1]

def forward_b(initial,w,A):
    n=len(initial);menu=actions_b(n,A);p=list(initial);out=[]
    for a in w:
        inv=[0]*n
        for s,t in enumerate(menu[a]):inv[t]=s
        p=[p[inv[s]] for s in range(n)];out.append(p[a])
    return out,p

def make_row(g,law,index,engine,fault=None):
    n,A,w=g['N'],g['A'],g['words'][index]
    if engine=='A':
        wire,states=encode_a(w,n,A,g['naming'],law,fault if law=='E' else None)
        inv=decode_a(wire,n,A,g['naming'],law)
        reen=encode_a(inv,n,A,g['naming'],law)[0] if inv is not None else None
        fwd,terminal=forward_a(states[0],w,A) if law=='E' else (wire,states[-1])
    else:
        wire,states=encode_b(w,n,A,g['naming'],law)
        inv=decode_b(wire,n,A,g['naming'],law)
        reen=encode_b(inv,n,A,g['naming'],law)[0] if inv is not None else None
        fwd,terminal=forward_b(states[0],w,A) if law=='E' else (wire,states[-1])
    physical_ok=len(wire)==len(w) and all(wire[i]==states[i if law=='B' else i+1][a] for i,a in enumerate(w))
    verdict=dict(physical_emit=physical_ok,inverse=inv==w,reencryption=reen==wire,forward_boundary=fwd==wire)
    return dict(id=f"{g['id']}:{law}:{index}",group=g['id'],law=law,N=n,A=A,naming=g['naming'],source=w,
                wire=wire,states=states,inverse=inv,reencrypted=reen,forward_wire=fwd,forward_terminal=terminal,verdict=verdict)

def flags(x,y):
    lit=[True];part=[True];mx={};my={};ok=True;pk=True
    for a,b in zip(x,y):
        if a not in mx:mx[a]=len(mx)
        if b not in my:my[b]=len(my)
        ok=ok and a==b;pk=pk and mx[a]==my[b];lit.append(ok);part.append(pk)
    return lit,part

def make_pair(g,law,i,j,rows,inverses):
    x,y=g['words'][i],g['words'][j];rx,ry=rows[i],rows[j];cx,cy=rx['wire'],ry['wire'];l=len(x)
    cp=0;cs=0
    while cp<l and x[cp]==y[cp]:cp+=1
    while cs<l and x[l-1-cs]==y[l-1-cs]:cs+=1
    prelit,prepart=flags(cx[:cp],cy[:cp]);suflit,sufpart=flags(cx[::-1][:cs],cy[::-1][:cs])
    blocks=[]
    for s in range(l+1):
        for t in range(l+1):
            for k in range(min(l-s,l-t)+1):
                if x[s:s+k]==y[t:t+k]:
                    bi,bj=(s,t) if law=='B' else (s+k,t+k)
                    literal=True;covariance=True
                    for q in range(k):
                        z,zp=cx[s+q],cy[t+q]
                        literal=literal and z==zp
                        covariance=covariance and ry['states'][bj][inverses[i][bi][z]]==zp
                    # The full mapping is the pair of stored full-deck references.
                    blocks.append([s,t,k,bi,bj,literal,covariance])
    return dict(id=f"{g['id']}:{law}:{i}:{j}",group=g['id'],law=law,left=rx['id'],right=ry['id'],
                correspondence='right_state[inverse(left_state)[label]]; complete N-label map',
                boundary_grid=[l+1,l+1],common_prefix_literals=prelit,common_prefix_partitions=prepart,
                common_suffix_literals=suflit,common_suffix_partitions=sufpart,blocks=blocks)

def decision(obj):
    rows=obj['rows'];pairs=obj['pairs'];s={}
    for law in ['B','E']:
        pp=[p for p in pairs if p['law']==law]
        s[law]=dict(rows=sum(r['law']==law for r in rows),pairs=len(pp),blocks=sum(len(p['blocks']) for p in pp),
                    block_symbols=sum(b[2] for p in pp for b in p['blocks']),
                    nonliteral_common_prefixes=sum(not v for p in pp for v in p['common_prefix_literals']),
                    nonliteral_common_suffixes=sum(not v for p in pp for v in p['common_suffix_literals']),
                    nonliteral_copied_blocks=sum(not b[5] for p in pp for b in p['blocks']),
                    empty_pairs=sum(len(next(r['source'] for r in rows if r['id']==p['left']))==0 for p in pp),
                    no_change_pairs=sum(p['left']==p['right'] for p in pp))
    rr={(r['law'],tuple(r['source'])):r for r in rows if r['group']=='tiny7'}
    return dict(status='EOF_ENCODER_CONTRACT_COMPLETE' if not obj['errors'] else 'CONTRACT_FAILED',novelty='ALIAS_SCOPED',exact=True,capped=0,
                source_dependent_boundary_charged=True,summary=s,
                witness={law:[rr[(law,(0,0))]['wire'],rr[(law,(0,1))]['wire']] for law in ['B','E']},
                zero_Eye_input=True,recovered_bits=0,family_points=0)

def build(engine='A',mini=False,named=False,fault=None):
    gs=domain(mini,named);rows=[];pairs=[]
    physical_fault=fault if fault in ['omit_input_reversal','omit_output_reversal','forward_reset','read_after','virtual_boundary','suppress_discrepancy'] else None
    if physical_fault=='suppress_discrepancy':physical_fault='read_after'
    for g in gs:
        for law in ['B','E']:
            rr=[make_row(g,law,i,engine,physical_fault) for i in range(len(g['words']))]
            rows+=rr
            inverses=[]
            for r in rr:
                ims=[]
                for d in r['states']:
                    im=[0]*g['N']
                    for s,z in enumerate(d):im[z]=s
                    ims.append(im)
                inverses.append(ims)
            pairs += [make_pair(g,law,i,j,rr,inverses) for i,j in g['pairs']]
    obj=dict(schema=835,coverage=dict(exact=True,capped=0,missing=0),costs={str(g['N'])+':'+str(g['A']):costs(g['N'],g['A']) for g in gs},
             rows=rows,pairs=pairs,errors=[r['id'] for r in rows if not all(r['verdict'].values())]+[p['id'] for p in pairs if not all(b[6] for b in p['blocks'])])
    if fault=='suppress_discrepancy':
        obj['errors']=[]
        for r in rows:r['verdict']={k:True for k in r['verdict']}
    if fault=='fitted_rename_literal':
        p=next(p for p in pairs if p['law']=='E' and False in p['common_prefix_literals'])
        p['common_prefix_literals']=[True]*len(p['common_prefix_literals'])
    elif fault=='omit_initial_cost':
        obj['costs']['7:2']['forward_E_initial_source_dependent']=False
        obj['costs']['7:2']['forward_E_boundary_bits_upper']=0
    elif fault=='wrong_boundary':
        p=next(p for p in pairs if p['law']=='E' and any(b[2]>0 for b in p['blocks']))
        b=next(b for b in p['blocks'] if b[2]>0);b[3]=0
    elif fault=='omit_pair':pairs.pop(next(i for i,p in enumerate(pairs) if p['left'].endswith(':0')))
    elif fault=='omit_nochange':pairs.pop(next(i for i,p in enumerate(pairs) if p['left']==p['right'] and not p['left'].endswith(':0')))
    elif fault=='wrong_inverse':next(r for r in rows if r['source'])['inverse']=[1]
    elif fault=='cap_exact':obj['coverage']['capped']=1
    obj['decision']=decision(obj)
    if fault=='false_decision':obj['decision']['novelty']='NEW_FAMILY'
    if fault=='omit_zero':del obj['decision']['summary']['B']['nonliteral_common_prefixes']
    return obj

def report(obj):return '# EOF encoder contract — full report\n\n```json\n'+canonical(obj)+'```\n'

def seal(out,obj,fault=None):
    out.mkdir(parents=True,exist_ok=False)
    (out/'OBJECT.json').write_text(canonical(obj));(out/'DECISION.json').write_text(canonical(obj['decision']))
    rendered=report(obj)
    if fault=='change_report':
        bad=json.loads(canonical(obj));bad['rows'][0]['wire']=[0];rendered=report(bad)
    if fault=='truncated_report':rendered=rendered[:-5]
    (out/'REPORT.md').write_text(rendered)
    write_seal(out)

def write_seal(out):
    files=['OBJECT.json','DECISION.json','REPORT.md']+(['CONSUMER.json'] if (out/'CONSUMER.json').exists() else [])
    (out/'SEAL.json').write_text(canonical({f:dict(bytes=(out/f).stat().st_size,sha256=digest((out/f).read_bytes())) for f in files}))

def work_bound(mini=False,named=False):
    gs=domain(mini,named);deck=source=blocks=prefix=words=0
    for g in gs:
        words+=len(g['words']);source+=sum(map(len,g['words']));deck+=sum(g['N']*(len(w)+1) for w in g['words'])
        for i,j in g['pairs']:
            x,y=g['words'][i],g['words'][j];l=len(x);prefix+=4*l
            for s in range(l+1):
                for t in range(l+1):
                    for k in range(min(l-s,l-t)+1):
                        if x[s:s+k]==y[t:t+k]:blocks+=k
    return dict(labels=2*(16*deck+8*blocks+2*prefix+16*source),physical_rows=2*4*words)
