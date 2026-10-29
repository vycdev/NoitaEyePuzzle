#!/usr/bin/env python3
"""Post-closure synthetic cross-schema adapter test."""
import copy
import rebuild as r
import historical_adapter as h

def obstruction(pairs):
    f={};i={}
    for x,y in pairs:
        if (x in f and f[x]!=y) or (y in i and i[y]!=x):
            return {'source':x,'target':y,'source_expected':f.get(x),'target_expected_source':i.get(y)}
        f[x]=y;i[y]=x
    return None

def historical(new,bodies):
    rows=[]
    for z in new['rows']:
        c=z['coordinate'];co=z['core'];a=bodies[c['i']];b=bodies[c['j']];cp=[(x,y) for x,y,_,_ in r.core_pairs(a,b,c)]
        prefix=z['literal_prefix'];pre=z['literal_preceding'];pt=pre['termination'];pr=prefix['termination']
        op={'kind':pr['kind'],'index':prefix['length']}
        if pr['kind']=='mismatch':op.update(source=pr['values'][0],target=pr['values'][1])
        pd={'kind':pt['kind']}
        if pt['kind']=='mismatch':pd.update(source_index=pt['positions'][0],target_index=pt['positions'][1],source=pt['values'][0],target=pt['values'][1])
        o={'id':c['id'],'bodies':[r.NAMES[c['i']],r.NAMES[c['j']]],'coordinates':[[c['start'],c['end']],[c['other_start'],c['other_end']]],'length':c['length'],'offset':c['offset'],'distinct':co['distinct'],'repeat_constraints':co['repeats'],'literal_equalities':co['literal'],'core_signature':co['source_signature'],'forward_map':[x[:2] for x in co['forward']],'inverse_map':[x[:2] for x in co['inverse']],'support':{'source':[x[0] for x in co['forward']],'target':[x[0] for x in co['inverse']]},'fixed_opening_cuts':z['cuts']['fixed'],'detector_cuts':z['cuts']['detector'],'start_minus_detector_cuts':[c['start']-z['cuts']['detector'][0],c['other_start']-z['cuts']['detector'][1]],'start_minus_fixed_cuts':[c['start']-z['cuts']['fixed'][0],c['other_start']-z['cuts']['fixed'][1]],'common_reset_prefix':op,'literal_aligned_preceding_suffix':pre['length'],'preceding_termination':pd}
        for side in ('left','right'):
            s=z['sides'][side];fl,av=r.traverse(a,b,c,side); cg=s['core_growth'];n=cg['length'];accepted=cp+[(x,y) for x,y,_,_ in fl[:n]]
            if cg['termination']['kind']=='boundary':ct={'kind':'boundary','source_end':cg['termination']['source'],'target_end':cg['termination']['target']}
            else:ct={'kind':'conflict',**obstruction(accepted+[(fl[n][0],fl[n][1])])}
            rg=s['reset_growth'];m=rg['length'];sl=fl[:m];nat=sl[::-1] if side=='left' else sl
            if rg['termination']['kind']=='boundary':rt={'kind':'boundary','source_end':rg['termination']['source'],'target_end':rg['termination']['target']}
            else:rt={'kind':'pattern_conflict','next_source':fl[m][0],'next_target':fl[m][1]}
            tab=[]
            for t in s['requested']:
                pairs=cp+[(x,y) for x,y,_,_ in fl[:t['used']]]
                tab.append({'requested':t['requested'],'available_source':av[0],'available_target':av[1],'used':t['used'],'clipped':t['clipped'],'source_signature':t['source_signature'],'target_signature':t['target_signature'],'reset_equal':t['reset_compatible'],'core_compatible':t['core_compatible'],'obstruction':obstruction(pairs)})
            o[side]={'core':{'extended_map':[list(x) for x in sorted(set(accepted))],'length':n,'termination':ct},'reset':{'length':m,'source_signature':r.sig([x[0] for x in nat]),'target_signature':r.sig([x[1] for x in nat]),'compatible_with_core':s['reset_core_compatible'],'concatenation_obstruction':obstruction(cp+[(x,y) for x,y,_,_ in sl]),'termination':rt},'table':tab}
        rows.append(o)
    return {'schema':'synthetic-historical','rows':rows,'overlap':{'components':new['overlap']['components'],'total_unique_endpoint_coverage':new['overlap']['total'],'unique_endpoint_coverage':new['overlap']['coverage']}}

def main():
    new=r.load(r.G/'pilot.json');bodies=[[k%83 for k in range(n)] for n in [115]*8+[107]]
    old=historical(new,bodies); clean=h.compare(old,new,bodies);assert not clean['differences'],clean['differences'][:1]
    old['rows'][0]['offset']=123; bad=h.compare(old,new,bodies);assert any(d['field']=='P01/offset' for d in bad['differences'])
    r.dump(r.P/'ADAPTER_SYNTHETIC_TEST.json',{'status':'PASS','utc':r.stamp(),'checks':clean['checks'],'corrupted_offset_detected':True,'scope':'Post-cache synthetic cross-schema test; cannot retroactively satisfy pre-input pilot ordering.'})
if __name__=='__main__':main()
