"""Independent final consumer. Parse rendered report before reading object bytes.

No production transitions, inverse, block iterator, reducer or renderer imported.
Domain shares only the frozen literal source recipe/schema.
"""
import json
from collections import Counter
from corpus import corpus

def serial(x): return (json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True)+'\n').encode()

def reference(w,n,a,name,law):
    state={s:(s if name=='identity' else n-1-s) for s in range(n)}
    states=[list(state.values())]; out=[]; inp=w[:] if law=='B' else w[::-1]
    for letter in inp:
        out.append(state[letter]); nextstate={}
        for s in range(n):
            t=s
            if letter and s==letter: t=(letter+1)%a
            elif letter and s==(letter+1)%a: t=letter
            nextstate[s]=state[(t+n//2)%n]
        state=nextstate; states.append([state[s] for s in range(n)])
    wire=out if law=='B' else out[::-1]
    return wire,states if law=='B' else states[::-1],dict(input=inp,raw=out,decks=states,kind='post')

def decode(wire,n,a,name,law):
    label_slot={label:(label if name=='identity' else n-1-label) for label in range(n)}; ans=[]
    for y in (wire if law=='B' else wire[::-1]):
        letter=label_slot[y]
        if letter>=a: return None
        ans.append(letter)
        for label in label_slot:
            t=(label_slot[label]-n//2)%n
            if letter and t==letter: t=(letter+1)%a
            elif letter and t==(letter+1)%a: t=letter
            label_slot[label]=t
    return ans if law=='B' else ans[::-1]

def pattern(word):
    # First occurrence index defines the equality partition, independently of labels.
    first={}
    return [first.setdefault(label,i) for i,label in enumerate(word)]

def check(report_bytes,object_bytes,decision_bytes):
    errors=Counter(); witnesses={}
    def test(ok,code,witness=None):
        if not ok:
            errors[code]+=1
            if code not in witnesses: witnesses[code]=witness
    header=b'# Step837 full physical catalogue\nDecision: '
    before,rest=report_bytes.split(b'\n```json\n',1)
    assert rest.endswith(b'```\n')
    bundle=json.loads(rest[:-4]); obj=bundle['object']; decision=bundle['decision']
    # A semantic consumer failure is collected rather than throwing or returning early.
    test(report_bytes.startswith(header),'report_header')
    test(before==header[:-len(b'Decision: ')]+b'Decision: '+decision['status'].encode(),'rendered_decision')
    test(object_bytes==serial(obj),'object_report_equality')
    test(decision_bytes==serial(decision),'decision_report_equality')
    expected_render=header+decision['status'].encode()+b'\n```json\n'+serial(bundle)+b'```\n'
    test(report_bytes==expected_render,'full_report_equality')
    claims=dict(no_doubles=True,inverse=True,covariance=True,B_literal_opening=True,
                E_literal_ending=True,E_literal_opening=False,fixed_forward_causal=False,
                alias_scoped=True,naming_null_credit=0,EOF_emitted=False)
    costs=dict(source_dependent_boundary=True,boundary_bits='ceil(log2(N!)) upper bound',
               global_naming_counted_once=True,orientation=True,EOF=True,source_naming=True,
               buffers='L*ceil(log2(A))+L*ceil(log2(N))+deck+counters',latency='EOF')
    test(obj['schema']==1,'schema'); test(obj['claims']==claims,'theorem_interface')
    test(obj['cost']==costs,'anticipatory_cost')
    specs,pairs=corpus(obj['mini'])
    if obj['naming_companion']: specs=[dict(s,name='reversal') for s in specs]
    expected_rows=[(s,law) for law in ('B','E') for s in specs]
    test(len(obj['rows'])==len(expected_rows),'row_domain')
    sums={law:{k:0 for k in ('rows','pairs','blocks','block_labels','nonliteral_blocks',
          'nonliteral_prefix','nonliteral_suffix','empty_pairs','nochange_pairs','zero_prefix',
          'zero_suffix','zero_blocks','inverse_bad','covariance_bad','partition_bad',
          'nodouble_bad','forward_bad','boundary_bad')} for law in ('B','E')}
    inverses=[]; visited_rows=0
    for rid,(row,(spec,law)) in enumerate(zip(obj['rows'],expected_rows)):
        visited_rows+=1; w=spec['w']; n=spec['N']; a=spec['A']; length=len(w); counts=sums[law]
        counts['rows']+=1
        test(all(row[k]==v for k,v in spec.items()) and row['law']==law,'source_domain',rid)
        wire,q,trace=reference(w,n,a,spec['name'],law)
        test(row['trace']==trace,'actual_physical_trace',rid)
        test(row['wire']==wire,'emitted_wire',rid)
        test(row['q']==q,'aligned_boundaries',rid)
        test(len(row['wire'])==length,'no_virtual_boundary',rid)
        # Decode observed wire, not the expected reference wire.
        decoded=decode(row['wire'],n,a,spec['name'],law)
        test(row['decoded']==decoded,'inverse_record',rid)
        test(decoded==w,'source_recovery',rid)
        re=None if decoded is None else reference(decoded,n,a,spec['name'],law)[0]
        test(row['reencrypted']==re,'reencryption_record',rid)
        test(re==row['wire'],'exact_reencryption',rid)
        bad_inverse=decoded!=w or re!=row['wire']; counts['inverse_bad']+=bad_inverse
        double=any(row['wire'][t]==row['wire'][t+1] for t in range(max(0,length-1)))
        counts['nodouble_bad']+=double; test(not double,'no_doubles',rid)
        if law=='E':
            g=row['q'][0][:]; gs=[g[:]]; outputs=[]
            for letter in w:
                new=[]
                for s in range(n):
                    t=(s-n//2)%n
                    if letter and t==letter: t=(letter+1)%a
                    elif letter and t==(letter+1)%a: t=letter
                    new.append(g[t])
                g=new; gs.append(g[:]); outputs.append(g[letter])
            test(row['forward']==dict(initial=row['q'][0],decks=gs,wire=outputs),'forward_representation',rid)
            test(outputs==row['wire'],'forward_emission',rid)
            counts['forward_bad']+=outputs!=row['wire']
        else: test(row['forward'] is None,'B_forward_field',rid)
        ir=[]
        for deck in row['q']:
            test(len(deck)==n and set(deck)==set(range(n)),'deck_bijection',rid)
            ir.append({label:s for s,label in enumerate(deck)})
        inverses.append(ir)
    m=len(specs); expected_pairs=[(u+offset,v+offset) for offset in (0,m) for u,v in pairs]
    test([(p['u'],p['v']) for p in obj['pairs']]==expected_pairs,'pair_domain')
    visited_pairs=visited_blocks=0
    # Even domain omissions do not prevent semantic checks of every retained record.
    for pid,pair in enumerate(obj['pairs']):
        visited_pairs+=1; u=pair['u']; v=pair['v']; x=obj['rows'][u]; y=obj['rows'][v]
        law=x['law']; counts=sums[law]; counts['pairs']+=1
        sx=x['w']; sy=y['w']; wx=x['wire']; wy=y['wire']
        counts['empty_pairs']+=not sx; counts['nochange_pairs']+=sx==sy
        bc=[]
        for k in range(len(sx)+1):
            if law=='B': se=sx[:k]==sy[:k]; we=wx[:k]==wy[:k]
            else: se=sx[len(sx)-k:]==sy[len(sy)-k:]; we=wx[len(sx)-k:]==wy[len(sy)-k:]
            bc.append([k,se,we]); counts['boundary_bad']+=se!=we
            test(se==we,'literal_boundary_biconditional',[pid,k])
        test(pair['boundary_checks']==bc,'boundary_records',pid)
        p=s=0
        for i in range(min(len(sx),len(sy))):
            if sx[i]!=sy[i]: break
            p+=1
        for i in range(min(len(sx),len(sy))):
            if sx[-1-i]!=sy[-1-i]: break
            s+=1
        pref=[[k,wx[:k]==wy[:k]] for k in range(p+1)]
        suff=[[k,wx[len(sx)-k:]==wy[len(sy)-k:]] for k in range(s+1)]
        test(pair['prefixes']==pref,'prefix_records',pid); test(pair['suffixes']==suff,'suffix_records',pid)
        for k,literal in pref:
            counts['zero_prefix']+=k==0; counts['nonliteral_prefix']+=not literal
            if law=='B': test(literal,'literal_B_opening',pid)
        for k,literal in suff:
            counts['zero_suffix']+=k==0; counts['nonliteral_suffix']+=not literal
            if law=='E': test(literal,'literal_E_ending',pid)
        # Independent all-offset/all-length generator, including empty at each boundary.
        expected_blocks=[]
        for i in range(len(sx)+1):
            for j in range(len(sy)+1):
                for k in range(min(len(sx)-i,len(sy)-j)+1):
                    if k and sx[i+k-1]!=sy[j+k-1]: break
                    visited_blocks+=1; counts['blocks']+=1; counts['block_labels']+=k
                    counts['zero_blocks']+=k==0
                    bx=i if law=='B' else i+k; by=j if law=='B' else j+k
                    literal=part=cov=fixed=True; seen_x={}; seen_y={}
                    for r in range(k):
                        ax=wx[i+r]; ay=wy[j+r]
                        literal &= ax==ay
                        part &= seen_x.setdefault(ax,r)==seen_y.setdefault(ay,r)
                        mapped=y['q'][by][inverses[u][bx][ax]]
                        cov &= mapped==ay; fixed &= mapped==ax
                    counts['nonliteral_blocks']+=not literal; counts['partition_bad']+=not part
                    counts['covariance_bad']+=not cov
                    expected_blocks.append([i,j,k,bx,by,literal,part,cov])
                    test(cov,'emitted_position_covariance',[pid,i,j,k])
                    test(part,'equality_partition',[pid,i,j,k])
                    # Literal iff the complete correspondence fixes queried emitted labels.
                    test(literal==fixed,'conditional_literal_contract',[pid,i,j,k])
        test(pair['blocks']==expected_blocks,'complete_block_records',pid)
    test(decision.get('summary')==sums,'aggregation_and_zero_records')
    bad=sum(s[k] for s in sums.values() for k in ('inverse_bad','covariance_bad','partition_bad','nodouble_bad','forward_bad','boundary_bad'))
    bad+=sums['B']['nonliteral_prefix']+sums['E']['nonliteral_suffix']
    expected_decision=dict(status='EXACT' if bad==0 else 'DISCREPANCY',complete=True,capped=False,summary=sums)
    test(decision==expected_decision,'exact_decision')
    test(decision.get('complete') is True and decision.get('capped') is False,'cap_not_exact')
    test(bad==0,'lawful_contract')
    return dict(accepted=not errors,semantic_completed=True,visited_rows=visited_rows,
                visited_pairs=visited_pairs,visited_blocks=visited_blocks,
                errors=dict(sorted(errors.items())),first_witness=witnesses,
                summary=sums)
