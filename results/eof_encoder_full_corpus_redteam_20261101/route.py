"""Production aggregation, full rendered report, and prospectively fixed faults."""
import json
import math
from corpus import corpus,blocks,lengths
from engines import primary,secondary

def canonical(obj): return (json.dumps(obj,sort_keys=True,separators=(',',':'),ensure_ascii=True)+'\n').encode()
CLAIMS=dict(no_doubles=True,inverse=True,covariance=True,B_literal_opening=True,
            E_literal_ending=True,E_literal_opening=False,fixed_forward_causal=False,
            alias_scoped=True,naming_null_credit=0,EOF_emitted=False)
COST=dict(source_dependent_boundary=True,boundary_bits='ceil(log2(N!)) upper bound',
          global_naming_counted_once=True,orientation=True,EOF=True,source_naming=True,
          buffers='L*ceil(log2(A))+L*ceil(log2(N))+deck+counters',latency='EOF')

def partition(values):
    seen={}; out=[]
    for x in values:
        if x not in seen: seen[x]=len(seen)
        out.append(seen[x])
    return out

def pair_record(rows,u,v,inverse_cache):
    x=rows[u]; y=rows[v]; law=x['law']; p,s=lengths(x['w'],y['w']); records=[]
    inv=inverse_cache[u]
    for i,j,k in blocks(x['w'],y['w']):
        bx=i if law=='B' else i+k; by=j if law=='B' else j+k
        literal=part=cov=True; left_seen={}; right_seen={}
        for r in range(k):
            ax=x['wire'][i+r]; ay=y['wire'][j+r]
            literal &= ax==ay
            part &= left_seen.setdefault(ax,r)==right_seen.setdefault(ay,r)
            cov &= y['q'][by][inv[bx][ax]]==ay
        records.append([i,j,k,bx,by,literal,part,cov])
    prefixes=[[k,x['wire'][:k]==y['wire'][:k]] for k in range(p+1)]
    suffixes=[[k,x['wire'][len(x['w'])-k:]==y['wire'][len(y['w'])-k:]] for k in range(s+1)]
    bc=[]
    for k in range(len(x['w'])+1):
        if law=='B': sx=x['w'][:k]; sy=y['w'][:k]; xx=x['wire'][:k]; yy=y['wire'][:k]
        else: sx=x['w'][len(x['w'])-k:]; sy=y['w'][len(y['w'])-k:]; xx=x['wire'][len(x['w'])-k:]; yy=y['wire'][len(y['w'])-k:]
        bc.append([k,sx==sy,xx==yy])
    return dict(u=u,v=v,prefixes=prefixes,suffixes=suffixes,blocks=records,boundary_checks=bc)

def summarize(obj):
    sums={law:dict(rows=0,pairs=0,blocks=0,block_labels=0,nonliteral_blocks=0,
                   nonliteral_prefix=0,nonliteral_suffix=0,empty_pairs=0,nochange_pairs=0,
                   zero_prefix=0,zero_suffix=0,zero_blocks=0,inverse_bad=0,
                   covariance_bad=0,partition_bad=0,nodouble_bad=0,forward_bad=0,boundary_bad=0) for law in ('B','E')}
    for row in obj['rows']:
        d=sums[row['law']]; d['rows']+=1
        d['inverse_bad']+=row['decoded']!=row['w'] or row['reencrypted']!=row['wire']
        d['nodouble_bad']+=any(a==b for a,b in zip(row['wire'],row['wire'][1:]))
        d['forward_bad']+=row['law']=='E' and row['forward']['wire']!=row['wire']
    for pair in obj['pairs']:
        x=obj['rows'][pair['u']]; y=obj['rows'][pair['v']]; d=sums[x['law']]; d['pairs']+=1
        d['empty_pairs']+=len(x['w'])==0; d['nochange_pairs']+=x['w']==y['w']
        d['boundary_bad']+=sum(a!=b for k,a,b in pair['boundary_checks'])
        for k,literal in pair['prefixes']:
            d['zero_prefix']+=k==0; d['nonliteral_prefix']+=not literal
        for k,literal in pair['suffixes']:
            d['zero_suffix']+=k==0; d['nonliteral_suffix']+=not literal
        for i,j,k,bx,by,literal,part,cov in pair['blocks']:
            d['blocks']+=1; d['block_labels']+=k; d['zero_blocks']+=k==0
            d['nonliteral_blocks']+=not literal; d['partition_bad']+=not part; d['covariance_bad']+=not cov
    return sums

def decide(obj):
    summary=summarize(obj)
    bad=sum(s[k] for s in summary.values() for k in ('inverse_bad','covariance_bad','partition_bad','nodouble_bad','forward_bad','boundary_bad'))
    bad+=summary['B']['nonliteral_prefix']+summary['E']['nonliteral_suffix']
    return dict(status='EXACT' if bad==0 else 'DISCREPANCY',complete=True,capped=False,summary=summary)

def render(obj,decision):
    return ('# Step837 full physical catalogue\nDecision: '+decision['status']+'\n```json\n').encode()+canonical(dict(object=obj,decision=decision))+b'```\n'

def build(engine='A',mini=False,fault='none',companion='none'):
    specs,pairs=corpus(mini)
    if companion=='naming':
        specs=[dict(s,name='reversal') for s in specs]
    rows=[]; pp=[]; f=primary if engine=='A' else secondary
    physical=fault if fault in ('omit_input','omit_output','fixed_reset') else 'omit_output' if fault=='suppress' else 'none'
    for law in ('B','E'):
        offset=len(rows)
        rows.extend(f(s,law,physical if law=='E' else 'none') for s in specs)
        cache=[]
        for row in rows:
            ir=[]
            for deck in row['q']:
                inv=[0]*len(deck)
                for slot,label in enumerate(deck): inv[label]=slot
                ir.append(inv)
            cache.append(ir)
        pp.extend(pair_record(rows,offset+u,offset+v,cache) for u,v in pairs)
    obj=dict(schema=1,mini=mini,naming_companion=companion=='naming',rows=rows,pairs=pp,claims=dict(CLAIMS),cost=dict(COST))
    if fault=='opening': obj['claims']['E_literal_opening']=True
    if fault=='cost': obj['cost']['source_dependent_boundary']=False
    if fault=='wrong_copy':
        for pair in obj['pairs']:
            if rows[pair['u']]['law']=='E':
                for b in pair['blocks']:
                    if b[2]:
                        b[3]=b[0]; b[4]=b[1]+b[2]
                        x=rows[pair['u']]; y=rows[pair['v']]
                        left=x['q'][b[3]]; right=y['q'][b[4]]
                        b[7]=all(right[left.index(label)]==target for label,target in zip(x['wire'][b[0]:b[0]+b[2]],y['wire'][b[1]:b[1]+b[2]]))
    if fault in ('empty','nochange'):
        for i,pair in enumerate(obj['pairs']):
            x=rows[pair['u']]['w']; y=rows[pair['v']]['w']
            if (fault=='empty' and not x) or (fault=='nochange' and x and x==y):
                del obj['pairs'][i]; break
    decision=decide(obj)
    if fault=='zero': del decision['summary']['E']['zero_prefix']
    if fault=='suppress':
        for d in decision['summary'].values():
            for k in ('inverse_bad','covariance_bad','partition_bad','nodouble_bad','forward_bad','boundary_bad'): d[k]=0
        decision['status']='EXACT'
    if fault=='cap': decision.update(status='EXACT',complete=False,capped=True)
    report=render(obj,decision)
    if fault=='report': report=report.replace(b'Decision: EXACT\n',b'Decision: DISCREPANCY\n',1)
    return obj,decision,report
