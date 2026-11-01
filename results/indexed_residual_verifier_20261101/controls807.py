"""Full report-route control rehearsal, before domain seal or pilot."""
from copy import deepcopy
from itertools import product
from common807 import *
from fixtures807 import fixtures,construct
from domain807 import supplied
from index807 import build,SuffixIndex
from core807 import graph
from chain807 import run_case,consume
def rehearse():
    out=G/'controls';records={};mutants=[]
    units=list(fixtures())
    for n in (23,24,26,27):
        units.append((f'length{n}',construct(['X'+'A'*n+'Y','ZZ'+'A'*n+'W']),24,3 if n>=26 else 0))
    units.append(('separators',construct(['AB','CD','XABCD']),3,0))
    for name,case,L,s in units:
        records[name]=run_case(case,L,s,name,out)
    def reject(name,base,change):
        cert,_,inp,pin,_=records[base];bad=deepcopy(cert);change(bad)
        path=out/(name+'.mutant.json');save(path,bad)
        got=consume(inp,pin,path)
        assert got['row']['label']=='FAILED_CONTROL',name
        mutants.append(dict(name=name,label=got['row']['label']))
    def coherent(c,runs):
        case=read(records['omitted_residual'][2])
        result=graph(case,c['L'],c['s'],runs,[],[],c['operations'])
        c.update(result)
    # All remaining listed runs and their entire graph are coherent; not just a stale count.
    reject('coherent_omitted_residual','omitted_residual',lambda c:coherent(c,c['runs'][:1]))
    reject('cross_separator','separators',lambda c:c['runs'].append([0,2,1,0,4]))
    reject('skip_left_extension','omitted_residual',lambda c:c['runs'].__setitem__(0,[0,1,1,2,4]))
    reject('duplicate_occurrence_pair','omitted_residual',lambda c:c['runs'].append(c['runs'][0]))
    reject('zero_offset_leak','zero_offset',lambda c:c['runs'].append([0,1,0,0,3]))
    reject('threshold23','length23',lambda c:c['runs'].append([0,1,1,1,24]))
    reject('threshold24_loss','length24',lambda c:c['runs'].clear())
    reject('trim3_origin','length27',lambda c:c['edges'].pop(0))
    reject('matching_overwrite_stale','matching_overwrite',lambda c:c['categories'].__setitem__('F',c['categories']['F']+1))
    reject('unequal_overwrite_join','unequal_overwrite',lambda c:c['runs'].append([0,1,1,1,8]))
    reject('unknown_promoted','unknown_provenance',lambda c:c.__setitem__('metadata_complete',True))
    reject('dropped_isolate','weighted_isolates',lambda c:c['blocks'].pop())
    reject('dropped_link','omitted_residual',lambda c:c['links'].pop())
    reject('count_loss','omitted_residual',lambda c:c['metrics'].__setitem__('R',c['metrics']['R']-1))
    reject('weight_loss','weighted_isolates',lambda c:c['weights'].__setitem__(0,99))
    reject('endpoint_loss','omitted_residual',lambda c:c['links'][0].__setitem__(0,99))
    reject('subset_upper_promotion','omitted_residual',lambda c:c.__setitem__('bound_kind','UPPER_EXACT'))
    # Parser ambiguity is rejected rather than silently picking one duplicate field.
    path=out/'duplicate_key.json';path.write_text('{"x":1,"x":2}')
    try:read(path);raise AssertionError('duplicate parser accepted')
    except ValueError:pass
    index=SuffixIndex(['AB','CD','XABCD']);starts=[0,3,6]
    assert index.query(starts[0],starts[2]+1)==2
    assert records['separators'][0]['runs']==[]
    matched=[];native={}
    for name,case,L,s,old in supplied():
        if name.split('_s')[0] not in ('CONTEXT_SHORT','CONTEXT_BREAK','SHARED_TWO','COORDINATE_BREAK'):continue
        c,*_=run_case(case,L,s,name,out);native[name]=c
    for s in (0,3):
        on=native[f'CONTEXT_SHORT_s{s}'];off=native[f'CONTEXT_BREAK_s{s}']
        a=native[f'SHARED_TWO_s{s}'];b=native[f'COORDINATE_BREAK_s{s}']
        assert on['metrics']['M']==1 and off['metrics']['M']==0
        assert a['metrics']['largest']==4 and b['metrics']['largest']==2
        assert a['forced_metrics']==b['forced_metrics']
        matched.append(dict(s=s,context=[on['metrics'],off['metrics']],coordinate=[a['metrics'],b['metrics']]))
    labels={};count=0
    for bits in product((False,True),repeat=9):
        st=dict(zip(passing(),bits));label=finalizer(st);labels[label]=labels.get(label,0)+1;count+=1
        row=dict(id='state',R=0,J=0,M=0,largest=0,label=label)
        p=out/'state.json';save(p,dict(state=st,row=row));got=read(p)
        assert parse(render([got['row']]))==[row] and finalizer(got['state'])==label
    assert len(labels)==7
    return dict(fixtures=len(units),rejected_mutants=mutants,parser_duplicate_rejected=True,
                finalizer_states=count,branches=labels,matched_controls=matched,
                required_control_added_after_pilot=False,all_actual_chain=True)
