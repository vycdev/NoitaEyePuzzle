"""Grade already-sealed practice selector blocks; never opens fresh answers."""
from sl1357_common import *
defs(ROOT/'scripts/cs1356_selector.py',{'observations'})
from sl1357_common import observations

def recall(B,N,wb,wn):
    rb=len(set(B)&set(wb))/len(wb) if wb else 1.
    rn=len(set(N)&set(wn))/len(wn) if wn else 1.
    return dict(row_recall=rb,name_recall=rn,combined_recall=(rb+rn)/2,all_wrong_contained=set(wb)<=set(B) and set(wn)<=set(N),selected_wrong_rows=len(set(B)&set(wb)),selected_wrong_names=len(set(N)&set(wn)),missed_rows=sorted(set(wb)-set(B)),missed_names=sorted(set(wn)-set(N)))

def run():
    clock('stage1_grade_before')
    seals=read(R/'STAGE1_SEALS.json');assert len(seals['rows'])==8
    assert seals['all24first_and24second_blocks_sealed_before_answers']
    f=read(R/'FREEZE.json');specs={s['tag']:s for s in read(ROOT/'results/confsel_1356_20261117/DEV_STATES.json')['states']}
    old={r['tag']:r for r in read(ROOT/'results/confsel_1356_20261117/STAGE1.json')['rows']}
    result=[]
    for i,s in enumerate(f['states']):
        tag=s['tag'];seal=next(r for r in seals['rows'] if r['tag']==tag)
        for field in ('output','evidence'):assert pin(ROOT/seal[field]['path'])==seal[field]
        sel=read(ROOT/seal['output']['path']);p=read(ROOT/s['packet']);out=read(ROOT/s['state'])
        ans=read(ROOT/specs[tag]['answer']);key=out['key']
        wb=[x for x in range(1,p['a']) if key['T'][x]!=ans['key']['T'][x]]
        wn=[r for r in range(p['n']) if key['q'][r]!=ans['key']['q'][r]]
        assert wb==old[tag]['wrong_rows'] and wn==old[tag]['wrong_names']
        arms={}
        for name,block in sel['selectors'].items():
            assert len(block['B'])==16 and len(block['N'])==13
            assert len(block['B2'])==16 and len(block['N2'])==13
            arms[name]=dict(**block,**recall(block['B'],block['N'],wb,wn),two_block=recall(block['B']+block['B2'],block['N']+block['N2'],wb,wn))
        for name,block in [('v2',sel['v2_control']),('1356',old[tag]['selected'])]:
            arms[name]=dict(B=block['B'],N=block['N'],**recall(block['B'],block['N'],wb,wn))
        assert arms['v2']['B']==old[tag]['v2']['B'] and arms['v2']['N']==old[tag]['v2']['N']
        rng=random.Random(135720000+i)
        rr=[recall(rng.sample(range(1,p['a']),16),rng.sample(range(p['n']),13),wb,wn) for _ in range(1024)]
        arms['random']={k:sum(r[k] for r in rr)/len(rr) for k in ('row_recall','name_recall','combined_recall','all_wrong_contained')}
        arms['random'].update(draws=1024,complete_blocks=sum(r['all_wrong_contained'] for r in rr))
        C,obs,freq,cells,goodcells=observations(p,key)
        diagnosis=[]
        for x in wb:
            diagnosis.append(dict(letter=x,label='SPACE' if x==26 else ABC[x],prefix_uses=freq[x],matched_prefix_paths=sum(o['matched'] and x in o['rows'] for o in obs),conflicting_prefix_paths=sum(not o['matched'] and x in o['rows'] for o in obs),prefix_only_best_delta=next(v['gain'] for v in old[tag]['row_diagnosis'] if v['letter']==x),suffix_joint_best_delta=sel['cf_row_scores'][x],onset_score=sel['loc_row_scores'][x],selected_by=[name for name,b in sel['selectors'].items() if x in b['B']]))
        nd=[dict(origin=r,current_name=key['q'][r],planted_name=ans['key']['q'][r],prefix_support=int(C[r,key['q'][r]]),suffix_pair_best_delta=sel['cf_name_scores'][r],onset_score=sel['loc_name_scores'][r],selected_by=[name for name,b in sel['selectors'].items() if r in b['N']]) for r in wn]
        row=dict(tag=tag,wrong_rows=wb,wrong_names=wn,arms=arms,onsets=sel['onsets'],absent=sel['absent'],wrong_row_diagnosis=diagnosis,wrong_name_diagnosis=nd,baseline=grade(p,ans,out),cf_status=sel['cf_status'],cf_seconds=sel['cf_seconds'],cf_evaluated=sel['evaluated'])
        result.append(row)
        print(json.dumps(dict(tag=tag,wrong_rows=len(wb),wrong_names=len(wn),arms={k:{z:v[z] for z in ('row_recall','name_recall','all_wrong_contained')} for k,v in arms.items()})),flush=True)
    metrics={}
    for name in ('S-LOC','S-CF','S-HYB','v2','1356','random'):
        metrics[name]={k:sum(r['arms'][name][k] for r in result)/8 for k in ('row_recall','name_recall','combined_recall')}
        metrics[name]['complete_blocks']=sum(r['arms'][name]['all_wrong_contained'] for r in result)
        if name.startswith('S-'):
            metrics[name]['complete_hard_states']=sum(r['arms'][name]['all_wrong_contained'] for r in result if r['tag'].startswith(('en0','fresh')))
            metrics[name]['two_block_coverage_ceiling']=sum(r['arms'][name]['two_block']['all_wrong_contained'] for r in result)
            metrics[name]['go']=metrics[name]['complete_blocks']>=3 and metrics[name]['complete_hard_states']>=1 and metrics[name]['combined_recall']>metrics['v2']['combined_recall'] if 'v2' in metrics else None
    for name in ('S-LOC','S-CF','S-HYB'):
        v=metrics[name];v['go']=v['complete_blocks']>=3 and v['complete_hard_states']>=1 and v['combined_recall']>metrics['v2']['combined_recall']
    passing=[name for name in ('S-LOC','S-CF','S-HYB') if metrics[name]['go']]
    go=bool(passing)
    winner=max(passing,key=lambda name:(metrics[name]['complete_blocks'],metrics[name]['combined_recall'],-('S-LOC','S-CF','S-HYB').index(name))) if passing else None
    dump('STAGE1',dict(status='GO' if go else 'STOP',winner=winner,metrics=metrics,rows=result,all_development_answers_opened_only_after_sealing=True,fresh_answers_opened=False,two_block_caveat=f['two_block_upper_bound'],awake_seconds=clock('stage1_grade_after')))
    if not go:
        dump('STAGE2',dict(status='NOT_RUN_STAGE1_STOP',selector_certifications=0,selector_attempts=0,control_certifications=0,control_attempts=0,null_attempts=0,reason='Required Stage1 complete-block count and mean-recall condition failed. No recovery or null claim from unattempted calls.'))
        dump('STAGE3',dict(status='NOT_RUN_STAGE1_STOP',fresh_gate_ran=False,answers_remain_sealed=True,fresh_attempts=0,no_eye_input_access=True))
    checkpoint('Stage 1 '+('GO' if go else 'STOP')+' sealed suffix recall grading',extras=['scripts/sl1357_select.py','scripts/sl1357_suffix.cpp','scripts/sl1357_grade.py'])

if __name__=='__main__':run()
