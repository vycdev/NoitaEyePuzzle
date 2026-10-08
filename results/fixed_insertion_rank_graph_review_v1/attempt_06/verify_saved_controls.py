import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
SOURCE=Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle\results\fixed_insertion_rank_graph_v3')
LENGTHS=[98,102,117,101,136,123,118,119]
POSITIVE_SEEDS=list(range(2026100750,2026100756))
NEGATIVE_SEEDS=list(range(2026100760,2026100766))
ALPHABETS=[20,20,26,26,30,30]

def load_json(name): return json.loads((SOURCE/name).read_text(encoding='utf-8-sig'))
def encrypt(deck,k,key,plain):
    d=list(deck); out=[]; ranks=[]
    for ch in plain:
        r=key[ch]; ranks.append(r); out.append(d[r]); d.pop(r); d.insert(k,out[-1])
    return out,ranks

def repeated_rows(cipher_bodies,n,pivot0):
    labels=[x for x in range(n) if x!=pivot0]; groups={}; event_count=0
    for body_i,cb in enumerate(cipher_bodies):
        if not cb or cb[0]!=pivot0: raise AssertionError(('common pivot',body_i))
        pivot=cb[0]; owner={lab:lab for lab in labels}; owner[pivot]=None; last={pivot:0}
        for t,c in enumerate(cb):
            if t==0: form=None
            elif c==pivot:
                form=(0,{lab:1 for lab in labels})
            elif c in last:
                tags=[owner[x] for x,when in last.items() if x!=pivot and x!=c and when>last[c] and owner.get(x) is not None]
                o=owner.get(c)
                if o is None: form=None
                else:
                    co={lab:1 for lab in labels}
                    for tag in tags: co[tag]-=1
                    co[o]-=(len(tags)+2)
                    form=(1+len(tags),co)
            else: form=None
            if form is not None:
                a,co=form; vector=tuple(co[lab] for lab in labels)
                event={'body':body_i,'time':t,'cipher_label':c}
                groups.setdefault(vector,[]).append((event,a,co.copy()))
                event_count+=1
            old=pivot; owner[old],owner[c]=owner.get(c),owner.get(old); pivot=c; last[c]=t
    return labels,groups,event_count

def dense_saved_vertex(vertex,n):
    row=[0]*n; prev=-1
    for pair in vertex['coefficients_nonzero']:
        if len(pair)!=2: raise AssertionError(('bad sparse pair',vertex['id']))
        j,value=pair
        if not isinstance(j,int) or not 0<=j<n or j<=prev or not isinstance(value,int) or value==0: raise AssertionError(('bad sparse entry',vertex['id'],pair))
        row[j]=value; prev=j
    return tuple(row)

def exact_subset_reachable(weights,target):
    bits=1
    for value in weights: bits |= bits << value
    return bool((bits>>target)&1)

def verify_control(c,report_row,menu_index):
    n=c['N']; expected_lengths=LENGTHS
    if n!=83 or c['body_count']!=8 or c['body_lengths']!=expected_lengths or c['total_body_events']!=914: raise AssertionError(('body menu',c['seed']))
    if sum(c['body_lengths'])!=914: raise AssertionError(('length sum',c['seed']))
    positive=c['kind']=='positive'
    expected_seed=POSITIVE_SEEDS[menu_index] if menu_index<6 else NEGATIVE_SEEDS[menu_index-6]
    if c['seed']!=expected_seed: raise AssertionError(('seed menu',menu_index,c['seed']))
    if menu_index<6:
        if not positive or c['alphabet_size']!=ALPHABETS[menu_index] or c['k']!=41: raise AssertionError(('positive menu',c['seed']))
    else:
        if c['kind']!='negative_iid_uniform' or c.get('alphabet_size') is not None or c.get('k') is not None: raise AssertionError(('negative menu',c['seed']))
    ciphers=c['ciphertext_bodies'] if positive else c['cipher_bodies']
    if len(ciphers)!=8 or [len(x) for x in ciphers]!=expected_lengths: raise AssertionError(('cipher body lengths',c['seed']))
    if any(type(z) is not int or not 0<=z<n for body in ciphers for z in body): raise AssertionError(('cipher labels out of range',c['seed']))
    pivot=c['common_first_cipher_label']
    if any(body[0]!=pivot for body in ciphers): raise AssertionError(('common first cipher',c['seed']))
    replay_events=0; true_ranks=None; postfirst=None; side_by_label=None
    if positive:
        deck=c['initial_deck']; key=c['rank_key']; m=c['alphabet_size']; k=c['k']
        if len(deck)!=n or sorted(deck)!=list(range(n)): raise AssertionError(('initial deck permutation',c['seed']))
        if len(key)!=m or len(set(key.values()))!=m or any(type(r)!=int or not 0<=r<n for r in key.values()): raise AssertionError(('rank key size/injectivity',c['seed']))
        if set(''.join(c['plaintext_bodies']))!=set(key): raise AssertionError(('plaintext/key alphabet mismatch',c['seed']))
        if len(c['plaintext_bodies'])!=8 or [len(x) for x in c['plaintext_bodies']]!=expected_lengths: raise AssertionError(('plaintext body lengths',c['seed']))
        if any(x[0]!='A' for x in c['plaintext_bodies']): raise AssertionError(('positive first plaintext',c['seed']))
        true_ranks=[]
        for bi,(plain,expected_cipher) in enumerate(zip(c['plaintext_bodies'],ciphers)):
            actual,ranks=encrypt(deck,k,key,plain)
            if actual!=expected_cipher: raise AssertionError(('literal replay mismatch',c['seed'],bi))
            replay_events+=len(plain)
            true_ranks.append(ranks)
        if c['true_event_ranks']!=true_ranks: raise AssertionError(('saved true event ranks mismatch',c['seed']))
        first_rank=key[c['plaintext_bodies'][0][0]]
        postfirst=list(deck); first_label=postfirst[first_rank]; postfirst.pop(first_rank); postfirst.insert(k,first_label)
        if first_label!=pivot: raise AssertionError(('first output',c['seed']))
        labels=[x for x in range(n) if x!=pivot]
        side_by_label={lab:int(postfirst.index(lab)<k) for lab in labels}
    else:
        if c.get('initial_deck') is not None or c.get('rank_key') is not None: raise AssertionError(('null control carries key/deck',c['seed']))
        if any(body[0]!=0 for body in ciphers) or pivot!=0: raise AssertionError(('null fixed first cipher',c['seed']))
    labels,groups,eligible=repeated_rows(ciphers,n,pivot)
    if c['eligible_event_count']!=eligible: raise AssertionError(('eligible event count',c['seed'],c['eligible_event_count'],eligible))
    if c['deduplicated_row_count']!=len(groups) or len(c['vertices'])!=len(groups): raise AssertionError(('deduplicated count',c['seed']))
    vertex_by_row={}; event_to_vertex={}; all_saved_events=set()
    for v in c['vertices']:
        row=dense_saved_vertex(v,n-1)
        if row in vertex_by_row: raise AssertionError(('duplicate saved vertex row',c['seed'],v['id']))
        vertex_by_row[row]=v['id']
        expected_events=groups.get(row)
        if expected_events is None: raise AssertionError(('saved vertex row absent from independent construction',c['seed'],v['id']))
        refs={(e['body'],e['time'],e['cipher_label']) for e,_,_ in expected_events}
        actual_refs={(e['body'],e['time'],e['cipher_label']) for e in v['events']}
        if actual_refs!=refs: raise AssertionError(('vertex event references mismatch',c['seed'],v['id']))
        for ref in actual_refs:
            if ref in event_to_vertex: raise AssertionError(('event duplicated in saved vertices',c['seed'],ref))
            event_to_vertex[ref]=v['id']; all_saved_events.add(ref)
        if positive:
            for event,a,co in expected_events:
                actual_rank=a+sum(co[lab]*side_by_label[lab] for lab in labels)
                if actual_rank!=true_ranks[event['body']][event['time']]: raise AssertionError(('rank theorem vs literal rank',c['seed'],event,actual_rank,true_ranks[event['body']][event['time']]))
    expected_event_refs={(e['body'],e['time'],e['cipher_label']) for members in groups.values() for e,_,_ in members}
    if all_saved_events!=expected_event_refs or len(expected_event_refs)!=eligible: raise AssertionError(('event coverage',c['seed']))
    vertices={v['id']:dense_saved_vertex(v,n-1) for v in c['vertices']}
    if set(vertices)!=set(range(len(vertices))): raise AssertionError(('vertex ids',c['seed']))
    edge_set=set(); edge_dp_checks=0
    for cert in c['edge_certificates']:
        u,v=cert['u'],cert['v']
        if not (0<=u<v<len(vertices)) or (u,v) in edge_set: raise AssertionError(('edge endpoint/duplicate',c['seed'],u,v))
        delta=[a-b for a,b in zip(vertices[u],vertices[v])]
        sparse=[[i,d] for i,d in enumerate(delta) if d]
        if cert['difference_nonzero']!=sparse: raise AssertionError(('edge difference vector',c['seed'],u,v))
        abs_sum=sum(abs(d) for d in delta)
        if cert['abs_sum']!=abs_sum or cert['half_target']!=abs_sum//2: raise AssertionError(('edge subset metadata',c['seed'],u,v,abs_sum,cert['half_target']))
        reachable=(abs_sum%2==0 and exact_subset_reachable([abs(d) for d in delta if d],abs_sum//2))
        if cert.get('edge') is not True or reachable: raise AssertionError(('claimed edge has equal-rank sign assignment',c['seed'],u,v))
        edge_set.add((u,v)); edge_dp_checks+=1
        if positive:
            ranks_u=[true_ranks[e['body']][e['time']] for e in c['vertices'][u]['events']]
            ranks_v=[true_ranks[e['body']][e['time']] for e in c['vertices'][v]['events']]
            if set(ranks_u)&set(ranks_v): raise AssertionError(('edge does not separate planted ranks',c['seed'],u,v))
    if edge_dp_checks!=c['edge_count'] or len(edge_set)!=c['edge_count']: raise AssertionError(('edge count',c['seed']))
    adj=c['adjacency_hex']
    if len(adj)!=len(vertices): raise AssertionError(('adjacency row count',c['seed']))
    bits=[int(row,16) for row in adj]
    if any(bits[i]>>len(vertices) for i in range(len(vertices))): raise AssertionError(('adjacency high bits',c['seed']))
    decoded=set()
    for i,rowbits in enumerate(bits):
        if (rowbits>>i)&1: raise AssertionError(('adjacency self edge',c['seed'],i))
        for j in range(i+1,len(vertices)):
            a=(rowbits>>j)&1; b=(bits[j]>>i)&1
            if a!=b: raise AssertionError(('adjacency asymmetry',c['seed'],i,j))
            if a: decoded.add((i,j))
    if decoded!=edge_set or sum(row.bit_count() for row in bits)!=2*len(edge_set): raise AssertionError(('adjacency/cert mismatch',c['seed']))
    clique=c['greedy_clique']
    if len(set(clique))!=len(clique) or any(x not in vertices for x in clique): raise AssertionError(('clique ids',c['seed']))
    if any((min(u,v),max(u,v)) not in edge_set for ix,u in enumerate(clique) for v in clique[ix+1:]): raise AssertionError(('reported clique invalid',c['seed']))
    if c['clique_lower_bound']!=len(clique): raise AssertionError(('clique size mismatch',c['seed']))
    le_m=(len(clique)<=c['alphabet_size']) if positive else None
    if c.get('clique_le_m')!=le_m: raise AssertionError(('clique/m comparison',c['seed']))
    expected_report={k:c[k] for k in ['kind','seed','body_lengths','common_first_cipher_label','eligible_event_count','deduplicated_row_count','edge_count','greedy_clique','clique_lower_bound']}
    for key,value in expected_report.items():
        if report_row.get(key)!=value: raise AssertionError(('report summary mismatch',c['seed'],key))
    if positive and (report_row.get('alphabet_size')!=c['alphabet_size'] or report_row.get('clique_le_m')!=le_m): raise AssertionError(('report positive summary mismatch',c['seed']))
    return {'seed':c['seed'],'kind':c['kind'],'body_events':sum(map(len,ciphers)),'replayed_body_events':replay_events,'eligible_rows':eligible,'distinct_vertices':len(vertices),'edge_count':len(edge_set),'edge_dp_checks':edge_dp_checks,'clique_size':len(clique),'coefficient_rows_reconstructed':eligible,'literal_rank_formula_checks':eligible if positive else 0}

def main():
    if not HERE.is_dir(): raise FileNotFoundError(f'missing output directory {HERE}')
    out=HERE/'RESULT.json'
    if out.exists(): raise FileExistsError(f'refusing overwrite: {out}')
    controls=load_json('controls.json'); report=load_json('REPORT.json'); producer_start=load_json('STARTED.json'); producer_exec=load_json('EXECUTION.json'); summary_text=(SOURCE/'SUMMARY.md').read_text(encoding='utf-8-sig')
    if len(controls)!=12 or len(report['summary'])!=12: raise AssertionError('expected exactly 12 controls and summary rows')
    if report['status']!='PASS_SYNTHETIC_GRAPH_CALIBRATION': raise AssertionError(('report status',report['status']))
    if report['menu_assertions']!={'body_count':8,'body_lengths':LENGTHS,'total_body_events':914}: raise AssertionError(('report menu assertions',report['menu_assertions']))
    if producer_start['source_sha256']!=report['source_sha256'] or producer_exec['source_sha256']!=report['source_sha256']: raise AssertionError('producer metadata source pins differ')
    summaries=[]
    for i,(c,s) in enumerate(zip(controls,report['summary'])):
        summaries.append(verify_control(c,s,i))
        print(f'verified control {i+1}/12 seed={c["seed"]}',flush=True)
    pos=[x for x in summaries if x['kind']=='positive']; neg=[x for x in summaries if x['kind']=='negative_iid_uniform']
    if len(pos)!=6 or len(neg)!=6: raise AssertionError('positive/null partition')
    pos_bounds=[x['clique_size'] for x in pos]; neg_bounds=[x['clique_size'] for x in neg]
    if min(pos_bounds)!=8 or max(pos_bounds)!=10 or min(neg_bounds)!=11 or max(neg_bounds)!=13: raise AssertionError(('clique range summary',pos_bounds,neg_bounds))
    if 'Greedy clique lower bounds are 8-10 for positive m=20/26/30 plants and 11-13 for iid nulls.' not in summary_text: raise AssertionError('markdown summary claim differs')
    if 'This is a generated-control observation, not a statistical guarantee or actual-data screen.' not in summary_text: raise AssertionError('markdown scope statement absent')
    result={'status':'PASS_INDEPENDENT_SAVED_CONTROL_REVIEW','controls':len(summaries),'positive_controls':len(pos),'negative_controls':len(neg),'positive_replayed_bodies':sum(8 for _ in pos),'positive_replayed_events':sum(x['replayed_body_events'] for x in pos),'all_control_event_rows_reconstructed':sum(x['coefficient_rows_reconstructed'] for x in summaries),'positive_literal_rank_formula_checks':sum(x['literal_rank_formula_checks'] for x in summaries),'edge_certificates_checked_exactly':sum(x['edge_dp_checks'] for x in summaries),'reported_cliques_checked':len(summaries),'positive_clique_bounds':pos_bounds,'negative_clique_bounds':neg_bounds,'per_control':summaries,'limits':'Saved generated controls only. No graph search rerun, no actual-data screen, and no claim about unsampled controls.'}
    with out.open('x',encoding='utf-8',newline='\n') as f: json.dump(result,f,indent=2); f.write('\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ['per_control']},indent=2),flush=True)
if __name__=='__main__': main()



