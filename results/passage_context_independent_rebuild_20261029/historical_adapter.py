#!/usr/bin/env python3
"""Post-closure step 286 schema adapter. Does not change the frozen atlas."""
import json
from pathlib import Path
import rebuild as r
P=Path(__file__).resolve().parent; G=P/'generated'
OLD=Path('/Users/vycdev/code/NoitaEyePuzzle-lane12/results/eye_passage_context_atlas_20261029/ATLAS.json')

def compare(old,new,bodies):
    diffs=[]; checks=0; missing=[]; extras=[]
    def eq(path,a,b):
        nonlocal checks
        checks+=1
        if a!=b: diffs.append({'field':path,'old':a,'new':b})
    def obstruction(path,ob,pairs):
        nonlocal checks
        checks+=1
        if ob is None:
            return
        x=ob['source'];y=ob['target'];fx=ob.get('source_expected');iy=ob.get('target_expected_source')
        valid=(x,y) in pairs and ((fx is not None and fx!=y and (x,fx) in pairs) or (iy is not None and iy!=x and (iy,y) in pairs)) and (fx is None or (x,fx) in pairs) and (iy is None or (iy,y) in pairs)
        if not valid:diffs.append({'field':path,'old':ob,'new':'invalid obstruction in corresponding observed pairs'})
    eq('row count',len(old['rows']),len(new['rows']))
    for oldr,n in zip(old['rows'],new['rows']):
        c=n['coordinate']; core=n['core']; name=c['id']; a=bodies[c['i']];b=bodies[c['j']]
        def e(k,x,y):eq(name+'/'+k,x,y)
        e('id',oldr['id'],name);e('bodies',oldr['bodies'],[r.NAMES[c['i']],r.NAMES[c['j']]])
        e('coordinates',oldr['coordinates'],[[c['start'],c['end']],[c['other_start'],c['other_end']]])
        for k,v in [('length',c['length']),('offset',c['offset']),('distinct',core['distinct']),('repeat_constraints',core['repeats']),('literal_equalities',core['literal']),('core_signature',core['source_signature']),('forward_map',[x[:2] for x in core['forward']]),('inverse_map',[x[:2] for x in core['inverse']])]:e(k,oldr[k],v)
        e('support',oldr['support'],{'source':[x[0] for x in core['forward']],'target':[x[0] for x in core['inverse']]})
        e('fixed_opening_cuts',oldr['fixed_opening_cuts'],n['cuts']['fixed']);e('detector_cuts',oldr['detector_cuts'],n['cuts']['detector'])
        starts=[c['start'],c['other_start']]
        for key,cut in [('start_minus_detector_cuts',n['cuts']['detector']),('start_minus_fixed_cuts',n['cuts']['fixed'])]:e(key,oldr[key],[u-v for u,v in zip(starts,cut)])
        pre=n['literal_prefix'];op=oldr['common_reset_prefix'];e('prefix length',op.get('index'),pre['length']);e('prefix termination kind',op['kind'],pre['termination']['kind'])
        if op['kind']=='mismatch':e('prefix mismatch values',[op['source'],op['target']],pre['termination']['values'])
        e('preceding length',oldr['literal_aligned_preceding_suffix'],n['literal_preceding']['length'])
        t=oldr['preceding_termination'];u=n['literal_preceding']['termination'];e('preceding kind',t['kind'],u['kind'])
        if t['kind']=='mismatch':e('preceding witness',[t['source_index'],t['target_index'],t['source'],t['target']],u['positions']+u['values'])
        cp=[(x,y) for x,y,_,_ in r.core_pairs(a,b,c)]
        for side in ('left','right'):
            os=oldr[side];ns=n['sides'][side];fl,av=r.traverse(a,b,c,side)
            og=os['core'];ng=ns['core_growth'];e(side+'/core length',og['length'],ng['length']);e(side+'/core termination kind',og['termination']['kind'],ng['termination']['kind'])
            used=fl[:ng['length']]; allpairs=cp+[(x,y) for x,y,_,_ in used]
            # The old map includes the accepted side, whose entries are fully observed.
            e(side+'/extended map',og['extended_map'],[list(v) for v in sorted(set(allpairs))])
            if og['termination']['kind']=='conflict':
                ob=og['termination'];candidate=fl[ng['length']];e(side+'/core conflict pair',[ob['source'],ob['target']],list(candidate[:2]));obstruction(name+'/'+side+'/core obstruction',ob,allpairs+[(candidate[0],candidate[1])])
            else:
                e(side+'/core boundary',[og['termination']['source_end'],og['termination']['target_end']],[ng['termination']['source'],ng['termination']['target']])
            oo=os['reset'];nn=ns['reset_growth'];m=nn['length'];ff=fl[:m];natural=ff[::-1] if side=='left' else ff
            e(side+'/reset length',oo['length'],m);e(side+'/reset compatibility',oo['compatible_with_core'],ns['reset_core_compatible'])
            e(side+'/reset source signature',oo['source_signature'],r.sig([x[0] for x in natural]));e(side+'/reset target signature',oo['target_signature'],r.sig([x[1] for x in natural]))
            ot=oo['termination'];nt=nn['termination'];e(side+'/reset termination kind',ot['kind'],'pattern_conflict' if nt['kind']=='conflict' else 'boundary')
            if ot['kind']=='pattern_conflict': e(side+'/reset conflict pair',[ot['next_source'],ot['next_target']],list(fl[m][:2]))
            else:e(side+'/reset boundary',[ot['source_end'],ot['target_end']],[nt['source'],nt['target']])
            obstruction(name+'/'+side+'/reset core obstruction',oo['concatenation_obstruction'],cp+[(x,y) for x,y,_,_ in ff])
            e(side+'/requested count',len(os['table']),len(ns['requested']))
            for ot,nt in zip(os['table'],ns['requested']):
                q=nt['requested'];base=side+'/request '+str(q)+'/'
                for key,val in [('requested',q),('available_source',av[0]),('available_target',av[1]),('used',nt['used']),('clipped',nt['clipped']),('source_signature',nt['source_signature']),('target_signature',nt['target_signature']),('reset_equal',nt['reset_compatible']),('core_compatible',nt['core_compatible'])]:e(base+key,ot[key],val)
                pairs=cp+[(x,y) for x,y,_,_ in fl[:nt['used']]]
                obstruction(name+'/'+base+'obstruction',ot['obstruction'],pairs)
                if not nt['core_compatible'] and ot['obstruction'] is None:diffs.append({'field':name+'/'+base+'obstruction','old':None,'new':'required'})
    eq('overlap/components',old['overlap']['components'],new['overlap']['components'])
    eq('overlap/coverage',old['overlap']['unique_endpoint_coverage'],new['overlap']['coverage'])
    eq('overlap/total',old['overlap']['total_unique_endpoint_coverage'],new['overlap']['total'])
    return {'checks':checks,'differences':diffs,'missing_scientific_fields':missing,'new_only_fields':['positional witnesses','all reset/core obstructions','interval edges','per-side requested traversal description','both source and target signatures','boundary position metadata'],'scope':'Post-closure adapter; historical arbitrary obstruction witnesses checked against observed pairs. Historical schema has no positional core witnesses or interval edges.'}

def main():
    old=json.loads(OLD.read_text());new=r.load(G/'atlas.json');bodies=r.extract_cache(r.load(G/'source_cache.json'))
    result=compare(old,new,bodies);result['utc']=r.stamp();r.dump(P/'HISTORICAL_COMPARISON.json',result)
    print(json.dumps({'checks':result['checks'],'difference_count':len(result['differences']),'sample':result['differences'][:10]},indent=2))
if __name__=='__main__':main()
