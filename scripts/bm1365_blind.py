"""Full-budget selector-free row blanks on open practice-puzzle states only."""
import sys
sys.dont_write_bytecode=True
import json,random,shutil
import bm1365_run as b

def freeze():
    s=b.read(b.R/'STAGE1.json');assert s['stage2_eligible'];b.clock('stage2_freeze')
    k=max(p['k_max'] or 0 for p in s['plants'].values());cases=[dict(plant=p,packet=p,state=p+'_r716_s1',seed=13657000+i,cap=1500) for i,p in enumerate(('en0','en1'))];cases.append(dict(plant='null',packet='null_en0',state='en0_r716_s1',seed=13657002,cap=1500))
    b.write(b.R/'LNS_FREEZE.json',dict(utc=b.utc(),k=k,cases=cases,refill_cap=50 if k<=22 else 100,row_draw='independent uniform size-k subset of all27 rows, including forced identity0; no row selector',name_draw='unchanged1350 name_block from current key: selected-letter emissions and prefix disputes',accept='unchanged1360 exact legal nine-message certificate/re-encryption and suffix mean>=-2.46; retain highest-LM accepted key and use it as current state; retain original until first accept; no annealing between draws',full_budget=True,stop_on_certificate=False,stop_on_accept=False,per_case_cap=1500,verifier_reserve_seconds=45,control=dict(state='en0_r716_s1',cap=1500,seed=13657999),success='>=1/2 EN selected endpoints accepted,>=1007/1027 correct and equivalent; null no certificate or acceptance anywhere',source=b.pin(__file__),dependencies=[b.pin(b.ROOT/'scripts/bm1365_run.py'),b.pin(b.ROOT/'scripts/ln1350_lns.py')]))

def run():
    f=b.read(b.R/'LNS_FREEZE.json');assert b.pin(__file__)==f['source'];b.clock('stage2_before');b.common();b.defs(b.ROOT/'scripts/ln1350_lns.py',{'name_block'},b.__dict__);results=[]
    for case in f['cases']:
        start=b.awake();rng=random.Random(case['seed']);packet=b.read(b.G/'inputs'/(case['packet']+'.json'));current=b.read(b.G/'states'/(case['state']+'.json'));current_state=b.G/'states'/(case['state']+'.json');chosen=None;draws=[]
        while case['cap']-(b.awake()-start)>50:
            remain=case['cap']-(b.awake()-start);B=sorted(rng.sample(range(27),f['k']));N=b.name_block(packet,current['key'],B);tag=f'LNS_{case["plant"]}_{len(draws):03d}'
            cfg=dict(tag=tag,plant=case['plant'],kind='blind',packet=str((b.G/'inputs'/(case['packet']+'.json')).relative_to(b.ROOT)),state=str(current_state.relative_to(b.ROOT)),B=B,N=N,cap=min(f['refill_cap'],remain-46),seed=case['seed']+len(draws))
            if case['plant']!='null':cfg['answer']=str((b.G/'answers'/(case['plant']+'.json')).relative_to(b.ROOT))
            row=b.refill(cfg,'LNS');candidate=row.get('certified_best');accepted=bool(candidate and candidate.get('accept_rule',{}).get('accepted'));improved=accepted and (chosen is None or candidate['accept_rule']['suffix_lm']>chosen['certified_best']['accept_rule']['suffix_lm'])
            if improved:
                chosen=row;native=b.read(b.G/'outputs'/(tag+'.json'))['certified_best'];current=b.asout(native);current_state=b.G/'states'/(tag+'_accepted.json');b.write(current_state,current)
            row['selected_for_continuation']=improved;draws.append(row)
            b.event('LNS_DECISIONS',plant=case['plant'],draw=len(draws),accepted=accepted,selected_for_continuation=improved,truth_used_for_selection=False)
        rec=dict(plant=case['plant'],draws=len(draws),distinct_row_sets=len({tuple(r['blank_rows']) for r in draws}),accepted=chosen is not None,correct=chosen['certified_best'].get('correct') if chosen else None,selected_tag=chosen['tag'] if chosen else None,first_accepted_draw=next((i+1 for i,r in enumerate(draws) if r.get('certified_best',{}).get('accept_rule',{}).get('accepted')),None),any_certificate=any(r.get('certified_completions',0)>0 for r in draws),any_acceptance=any(r.get('certified_best',{}).get('accept_rule',{}).get('accepted') for r in draws),seconds=b.awake()-start,cap=case['cap'])
        results.append(rec);b.checkpoint('LNS_'+case['plant'],**rec)
    b.defs(b.ROOT/'scripts/tq1283_child.py',{'native_input','parse'},b.__dict__);shutil.copyfile(b.LANE/'generated/ln1350/search',b.G/'search');assert b.pin(b.G/'search')['sha256']=='a90c465737f9954d8e80fa9544ddbcf3a50cc87503edd792f35f6e9814540fba'
    c=f['control'];p=b.read(b.G/'inputs/en0.json');key=b.read(b.G/'states'/(c['state']+'.json'))['key'];ip=b.G/'inputs/CONTROL.native';op=b.G/'outputs/CONTROL.native';warm=b.G/'inputs/CONTROL.warm';b.native_input(p,ip);warm.write_text(' '.join(map(str,key['q']+sum(key['T'],[])))+'\n')
    run=b.timed([b.G/'search',ip,b.G/'lm_en.bin',op,1498.5,c['seed'],warm],'plain_control',1500);out=b.parse(op);wrapped=b.G/'outputs/CONTROL.json';b.write(wrapped,dict(best=dict(q=out['key']['q'],T=out['key']['T'],**{k:v for k,v in out.items() if k!='key'})))
    vp=b.G/'inputs/CONTROL_VERIFY.json';rp=b.G/'outputs/CONTROL_VERIFIED.json';b.write(vp,dict(packet=str(b.G/'inputs/en0.json'),answer=str(b.G/'answers/en0.json'),output=str(wrapped),report=str(rp)));b.timed([b.PY,'-B',b.__file__,'verify',vp],'control_verify',45)
    null=next(x for x in results if x['plant']=='null');go=any(x['plant']!='null' and x['accepted'] and x['correct']>=1007 for x in results) and not null['any_acceptance'] and not null['any_certificate']
    b.checkpoint('STAGE2',status='GO' if go else 'STOP',results=results,control=dict(**b.read(rp),**run),historical_control='1350 plain continuation0/6 at900s; one1500s arm rerun above',stage3_eligible=go)

if __name__=='__main__':globals()[sys.argv[1]]()
