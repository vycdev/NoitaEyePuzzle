from common726 import *
import shutil
def main():
    clock('stage2_before')
    O=ROOT/'results/coded_reader_cover_20261030';P=ROOT/'results/coded_input_deck_20261030'
    shutil.copyfile(P/'PROTOCOL.json',D/'reused705/PROTOCOL.json')
    for src,dst in [('analysis717.py','analysis726.py'),('run717.py','run726.py'),('worker717.cjs','worker726.cjs'),('validate717.py','validate726.py'),('controls717.py','toy_controls726.py'),('toys717.cjs','toys726.cjs')]:
        s=(O/src).read_text().replace('common717','common726').replace('analysis717','analysis726').replace('worker717','worker726').replace('machines717','machines726').replace('toys717','toys726')
        if dst=='analysis726.py':
            s=s.replace("sys.path.insert(0,str(OLD))","sys.path.insert(0,str(D/'reused705'))")
            s=s.replace('from scipy.stats import binom,beta','from scipy.stats import binom,beta\nimport consumers726 as C')
            s=s.replace('cp=BASE.cp;qs=BASE.qs;paired=BASE.paired','cp=BASE.cp;qs=BASE.qs;paired=C.paired')
            a=s.index('def run_events(S):');b=s.index('def score(p):',a);s=s[:a]+'run_events=C.run_events\n'+s[b:]
            s=s.replace("r=BASE.score(p);r['run_events']", "r=BASE.score(p)\n    r['S2']=C.s2(r['lag_counts'])\n    for name,v in zip(BASE.T.BINS,C.occupancy(r['lag_counts'],r['opportunities'])):r['occupancy_'+name]=v\n    r['hits']=C.floor_hits(r);r['joint']=C.j5(r['hits']);r['group_corner']=C.corner(r)\n    r.update(zip(('R','J','M'),C.rjm(p['S'],p['H'],BASE.RED)));r['E']=C.event(r)\n    r['run_events']")
            s=s.replace("r['E1W1_mask'][:49]=='1'*24+'0'*4+'1'*4+'0'*4+'1'*13", "C.mask_count(r['E1W1_mask'])")
            s=s.replace("bool(r['E'] and r['E8'] is not None and r['E8']<=.227)","C.event_e8(r)")
            s=s.replace("r['construction']=p.get('key',{}).get('construction')", "r['construction']=p.get('key',{}).get('construction')\n    r['measured_coverage']=p.get('coverage')")
            s=s.replace("v['construction_totals']={f:sum((r['construction'] or {}).get(f,0) for r in a) for f in ('candidates','valid','rejected')}","v['construction_totals']={f:sum((r['construction'] or {}).get(f,0) for r in a) for f in ('candidates','valid','rejected')}\n            v['gap_counts']={str(g):sum(r['gap_counts'][str(g)] for r in a) for g in range(2,13)}\n            v['gap_opportunities']={str(g):sum((1027-9*g) for r in a) for g in range(2,13)}\n            v['median_J_minus_own_null']=statistics.median(r['J'] for r in a)-statistics.median(r['J'] for r in rs if r['id']==arm+'_NULL' and(scope=='all' or r['language']==scope)) if any(r['id']==arm+'_NULL' and(scope=='all' or r['language']==scope) for r in rs) else None")
            s=s.replace('return BASE.kills(rs,ARMS)',"out={};K={r['trial']:r for r in rs if r['id']=='K0'}\n    for arm in ARMS:\n        a=[r for r in rs if r['id']==arm];ds=[r['J']-K[r['trial']]['J'] for r in a];p=paired([K[r['trial']]['joint'] for r in a],[r['joint'] for r in a]);sj=sum(r['joint'] for r in a);kj=sum(K[r['trial']]['joint'] for r in a)\n        reason='NO_DOUBLE_KILL' if C.no_double_kill(a) else 'MAP_KILL' if C.map_kill(ds) else 'BAND_KILL' if C.band_kill([r['S2'] for r in a]) else 'FLOOR_KILL' if C.floor_kill(sj,kj,p['p']) else None\n        out[arm]=dict(kill=reason,median_paired_J=statistics.median(ds),median_S2=statistics.median(r['S2'] for r in a),J5=sj,K0_J5=kj,floor_test=p)\n    return out")
            s=s.replace("all(bands[f]['q025']<=v<=bands[f]['q975'] for f,v in TARGET.items())",'C.target_band(bands)')
            s=s.replace("statistics.median(r['occupancy_5_8'] for r in a)>statistics.median(r['occupancy_1_4'] for r in a)","C.median_rise([r['occupancy_1_4'] for r in a],[r['occupancy_5_8'] for r in a])")
            s=s.replace("if m['null_corners']>=1 and not m['above_null']:","if C.null_reaches(m['null_corners'],m['above_null']):")
            s=s.replace("'FACTORY_FAULT',",'')
        if dst=='run726.py':
            s=s.replace("(a in arms or a=='P5_BASE')", "(a in arms or a in ('P5_BASE','K0'))")
            s=s.replace('717020000,16','726020000,16').replace('717100000','726100000').replace('717200000','726200000')
        if dst=='worker726.cjs':
            s=s.replace("const spec=menu.spec[q.id]", "const spec=menu.spec[q.id]")
            # Static-reader trace: equal-digit returns on sites outside the relative fork support.
            s=s.replace("different_digit_opportunities:0", "different_digit_opportunities:0,equal_digit_unmoved_hits:0,equal_digit_moved_hits:0,different_digit_chance_hits:0")
            s=s.replace("out[prefix+'_hits']+=p.S[i][t]===p.S[j][t];", "const hit=p.S[i][t]===p.S[j][t];out[prefix+'_hits']+=hit;if(hit){if(!same)out.different_digit_chance_hits++;else if(p.key.kind==='K0'&&p.key.d===0){let x=p.key.read[p.pt[i][t]];for(let u=t-1;u>d;u--)x=p.key.actions[p.pt[i][u]][x];const unmoved=p.key.actions[p.pt[i][d]][x]===p.key.actions[p.pt[j][d]][x];out[unmoved?'equal_digit_unmoved_hits':'equal_digit_moved_hits']++;}}")
        if dst=='validate726.py':s=s.replace("sys.path.insert(0,str(OLD/'reused611'))", "sys.path.insert(0,str(D/'reused705/reused611'))")
        if dst=='toys726.cjs':s=s.replace('717010000','726010000')
        if dst=='toy_controls726.py':
            s=s.replace("'FACTORY_FAULT',",'')
            s=s.replace('stage3_before','stage2_toys_before').replace('stage3_toy_checkpoint','stage2_toy_checkpoint')
        (D/dst).write_text(s)
    protocol=load(D/'original_PROTOCOL.json');protocol.update(step=726,namespace=726000000,arms=load(D/'MENU.json'),finalizer_order=['FAILED_CONTROL','NO_ELIGIBLE_ARM','KILLED','NO_MECHANISM','NULL_REACHES','UNPOWERED_COHORT','CODED_CANDIDATE','CODED_PARTIAL','MAP_TRADEOFF','NONE'],repair_budget=dict(no_value_before_pilot='unlimited within time, logged',no_value_after_pilot=2,wrong_value=1,formatting=3),planning=dict(arm_corner=.08,K0_corner=.03,null_corner=.03,arm_E=.0025,K0_E=.0015),pilot=dict(base=726100000,n=256,null_n=64),main=dict(base=726200000,min_n=2048,max_n=8192,null_n=512),constructor_correction=pin(D/'CONSTRUCTOR_CORRECTION.json'))
    save('PROTOCOL.json',protocol)
    save('CONTROL_CHECKLIST.json',dict(created_before_execution=dt.datetime.now(dt.timezone.utc).isoformat(),items={n:dict(status='PENDING',expected_rejection=why) for n,why in [('no-double kill','mutant ignores one double'),('MAP_KILL','mutant kills exact -10 tie'),('BAND_KILL','mutant excludes endpoint45'),('FLOOR_KILL','mutant kills exactly half'),('S2 reducer','mutant includes lag33'),('occupancy bins','mutant shifts bin endpoint'),('early-occupancy check','mutant rejects inclusive endpoint'),('J5','mutant uses any floor'),('combined corner reducer','mutant uses OR for component conjunction'),('E conjunction reducer','mutant uses any R/J/M component'),('E with E8 <= .227','mutant drops E requirement'),('R/J/M','mutant substitutes R for M'),('exact paired p','mutant omits equality in exact tail'),('T band','mutant checks any component'),('median rise','mutant permits equality'),('own-null comparison','mutant requires two null corners'),('13-run census','mutant includes common opening'),('mask count','mutant shortens one unequal run')]}))
    clock('stage2_pipeline_checkpoint')
if __name__=='__main__':main()
