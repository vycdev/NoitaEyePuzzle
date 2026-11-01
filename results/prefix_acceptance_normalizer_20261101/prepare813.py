"""Literal recipes and analytic domain counts; never invokes acceptance."""
import copy,json,math
from itertools import combinations
from common813 import *
from schema812 import validate,PAIRS

def finish(p):
    p['prefix']=[]
    for i,j in PAIRS:
        ds=[f['at'] for f in p['forks'] if i in f['group'] and j in f['group'] and not any(i in c and j in c for c in f['children'])]
        p['prefix'].append(min(ds) if ds else min(p['lengths'][i],p['lengths'][j]))
    opens=[max(t for (i,j),t in zip(PAIRS,p['prefix']) if k in (i,j)) for k in range(9)]
    p['noise_sites']=[[i,t] for i,n in enumerate(p['lengths']) for t in range(opens[i]+1,n)]
    p['motifs']=[{'size':1,'words':[[0],[1]],'groups':[{'body':i,'starts':[opens[i]+1],'offset':1} for i in (1,2)]}]
    validate(p);return p

def create():
    original=load('../literal_packet_support_20261101/PACKETS.json')
    ps=[copy.deepcopy(next(p for p in original if p['id']==name)) for name in ('A','B','B-zero')]
    allb=list(range(9));big=[0,1,3,4,5,6,7,8];term=[0,3,4,5,6,7,8];left=[0,3,4,5,6,7]
    c={'id':'C-all','version':'LPS812-v1','alphabet':2,'lengths':[5,6,4,5,5,5,5,5,5],
       'forks':[{'at':0,'group':allb,'children':[big,[2]]},{'at':1,'group':big,'children':[term,[1]]},{'at':2,'group':term,'children':[left,[8]]}],
       'noise_probability':[2,5],'copy_order':[0,1,2,3],'block_length':2,
       'edits':[{'children':[0,1],'words':[[0,0],[1,1]]},{'children':[0,1],'words':[[0,1],[1,0]]},{'children':[0,1],'words':[[0,0],[1,1]]}]}
    ps.append(finish(c))
    for name,changes in [('C-rootbad',[(0,[0])]),('C-middlebad',[(1,[0])]),('C-safe',[(0,[1]),(1,[1])])]:
        q=copy.deepcopy(c);q['id']=name
        for e,ch in changes:q['edits'][e]['children']=ch
        ps.append(finish(q))
    q=copy.deepcopy(c);q['id']='C-correlated';q['edits'][0]['words']=[[0,1]];q['edits'][1]['words']=[[0,0],[1,1]];q['edits'][2]['words']=[[0,1],[1,0]];ps.append(finish(q))
    d={'id':'D-short','version':'LPS812-v1','alphabet':2,'lengths':[5,6,4,5,5,5,5,5,5],
       'forks':[{'at':0,'group':allb,'children':[big,[2]]},{'at':2,'group':big,'children':[term,[1]]}],
       'noise_probability':[1,3],'copy_order':[0,1,2,3],'block_length':1,
       'edits':[{'children':[0,1],'words':[[0],[1]]},{'children':[0,1],'words':[[0],[1]]}]}
    ps.append(finish(d))
    db=copy.deepcopy(d);db['id']='D-boundary';db['block_length']=2;db['edits'][0]['words']=[[0,0],[1,1]];db['edits'][1]['words']=[[0,1],[1,0]];ps.append(finish(db))
    for name,ch in [('D-bad',[0]),('D-safe',[1])]:
        q=copy.deepcopy(db);q['id']=name;q['edits'][0]['children']=ch;ps.append(finish(q))
    q=copy.deepcopy(db);q['id']='D-terminal';q['lengths'][0]=3;q['edits'][1]['children']=[1];ps.append(finish(q))
    for p in ps:validate(p)
    bad=copy.deepcopy(ps[0]);bad['id']='INVALID';bad['edits'][0]['children']=[]
    return ps+[bad]

def domain(ps):
    rows=[]
    for p in ps:
        if p['id']=='INVALID':continue
        base=[] if p['id']=='A' else ([2] if p['id'].startswith('B') else ([3,4] if p['id'].startswith('C') else [1,3,4]))
        a=p['alphabet'];injs=[math.factorial(a)//math.factorial(a-len(f['children'])) for f in p['forks']]
        edits=[len(e['children'])*len(e['words']) for e in p['edits']]
        factors=[a**len(base),*injs,*edits]
        eq=sum(p['prefix']);neq=sum(t<min(p['lengths'][i],p['lengths'][j]) for (i,j),t in zip(PAIRS,p['prefix']))
        rows.append({'packet':p['id'],'base':base,'factors':factors,'assignments':math.prod(factors),
                     'weight':'1/'+str(math.prod(factors)), 'equality_obligations':eq,'inequality_obligations':neq,
                     'expected_status':('ZERO' if p['id'] in ('B-zero','C-rootbad','C-middlebad','D-bad') else 'POSITIVE')})
    return {'rows':rows,'total_assignments':sum(r['assignments'] for r in rows),'maximum_assignments':100000,
            'micro_full_tapes':[512,4096],'micro_total':4608,'expansion':'forbidden after seal',
            'weight_proof':'PROTOCOL.md conditional marginal; whole injection/word/child tuples retained',
            'pilot_factor':2,'cpu_cap':600,'delivery_cpu_reserve':20}

def controls():
    return [
      ['pre_split_omission','NO_CHANGE_THEOREM','legal pre-split equalities are invariants; tampered full tape separately rejected'],
      ['terminal_boundary','DETECTED','terminal last-equality misread as inequality'],
      ['ancestor_writer_erased','LOCAL_DETECTED_Z_NO_CHANGE','C root write at2 erased by middle edit; both sides still equal'],
      ['operation_order','DETECTED','edits moved before fork injections gives wrong normalizer'],
      ['duplicate_injection','LOCAL_DETECTED','812 validator rejects repeated tuple values'],
      ['word_correlation','LOCAL_DETECTED_Z_NO_CHANGE','unsupported hybrid token tuple rejected'],
      ['independent_pair_factors','DETECTED','same child draw destroys multiple descendant splits'],
      ['marginal_mass','DETECTED','single invisible completion assigned full-tape weight loses mass'],
      ['endpoint_prefix_fault','DETECTED_AT_FROZEN_DOMAIN','planted strict endpoint omission changes D-boundary'],
      ['pre_split_tamper','LOCAL_DETECTED','output at common pre-split coordinate changed on one body'],
      ['noise_self_replace','LOCAL_DETECTED','illegal replacement even though prefix-invisible'],
      ['unavailable_choice','LOCAL_DETECTED','empty permitted child support INVALID'],
      ['zero_route','PASS','universal zero certificate'],['unknown_route','PASS','unassessed is UNKNOWN'],
      ['cap_route','PASS','cap is UNKNOWN'],['missing_route','PASS','missing is UNKNOWN'],
      ['status_tamper','DETECTED','change ZERO to POSITIVE'],['weight_tamper','DETECTED','change rational normalizer'],
      ['certificate_tamper','DETECTED','remove child obstruction from zero certificate'],
      ['word_support_nochange','NO_CHANGE','lawful correlated support changes cannot alter acceptance'],
      ['copy_order_nochange','NO_CHANGE','copy order only changes untested suffix'],
      ['noise_probability_nochange','NO_CHANGE','any legal p integrates to one'],
      ['injection_tuple_marginal','PASS','complete injections uniform; child product shortcut not used'],
      ['micro_nonuniform_weights','PASS','unprojected KEEP/replace mass equals marginalized mass']]

if __name__=='__main__':
    entry('prepare');checkpoint('prepare_start',clock_checked=True)
    save('START.json',{'start_utc':'2026-11-01T09:07:57+00:00','hard_deadline':'2026-11-01T12:07:57+00:00','science_cutoff':'2026-11-01T11:37:57+00:00','cpu_cap':600,'workers':1,'threads':1})
    ps=create();save('PACKETS.json',ps);dd=domain(ps);assert dd['total_assignments']+4608<=100000;save('DOMAIN.json',dd)
    fixtures=[{'id':p['id'],'packet':p['id'],'route':'exact','expected':r['expected_status']} for p,r in zip(ps,dd['rows'])]
    fixtures += [{'id':'UNKNOWN','packet':'D-boundary','route':'unassessed','expected':'UNKNOWN'},
                 {'id':'CAP','packet':'D-boundary','route':'cap','expected':'UNKNOWN'},
                 {'id':'MISSING','packet':'D-boundary','route':'missing','expected':'UNKNOWN'},
                 {'id':'INVALID','packet':'INVALID','route':'exact','expected':'INVALID'}]
    save('FIXTURES.json',fixtures);save('CONTROLS_PLAN.json',controls())
    save('MICRO_DOMAIN.json',{'version':'LOCAL813-v1','scope':'local operators, NOT nine-body packets',
      'domains':[{'id':'M1','alphabet':2,'bodies':2,'length':3,'base_count':8,'fork_counts':[2],
        'forks':[{'at':0,'children':[[0],[1]]}],'noise_sites':[[0,2],[1,2]],'p':[1,3],
        'motif_words':[[0],[1]],'copies':[[0,1],[0,2],[1,1],[1,2]],
        'edits':[{'at':1,'children':[[0],[1]],'words':[[0,0],[1,1]]}], 'prefix':[0], 'full_tapes':512},
       {'id':'M2','alphabet':2,'bodies':3,'length':4,'base_count':16,'fork_counts':[2,2],
        'forks':[{'at':0,'children':[[0,1],[2]]},{'at':1,'children':[[0],[1]]}],
        'noise_sites':[[2,2]],'p':[2,5],'motif_words':[[0],[1]],'copies':[[2,1],[2,2]],
        'edits':[{'at':1,'children':[[0,1],[2]],'words':[[0,0],[1,1]]},{'at':2,'children':[[0],[1]],'words':[[0,1],[1,0]]}],
        'prefix':[1,0,0],'full_tapes':4096}]})
    pins={}
    for name in ('CONTRACT.md','PACKETS.json','DOMAIN.json','ATTEMPTS.json','REBUILD.json','boot754.py','schema812.py','validator812.py','observer812.py'):
        f=D.parent/'literal_packet_support_20261101'/name;b=f.read_bytes();pins[str(f.relative_to(D.parents[1]))]={'sha256':sha(b),'bytes':len(b)}
    save('INPUT_PINS.json',pins);save('ATTEMPTS.json',{'attempts':[],'prepilot_repairs':[]})
    checkpoint('prepare_complete',packets=len(ps),fixtures=len(fixtures),assignments=dd['total_assignments'],micro_tapes=4608)
    print(canonical({'packets':len(ps),'fixtures':len(fixtures),'prefix_assignments':dd['total_assignments'],'micro_full_tapes':4608}))
