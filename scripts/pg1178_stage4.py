"""Frozen gated puzzle-menu run; stop scheduling on any returned Eye witness."""
from pg1178_filter import *
from pg1178_eye import *

def summary(rows,schedule):
    stats={}
    for arm in ('real','decoy','parent0','parent1'):
        done=[r for r in rows if r['arm']==arm]
        total=sum(e['arm']==arm for e in schedule)
        counts=collections.Counter(r['status'] for r in done)
        counts['UNRUN']=total-len(done)
        stats[arm]=dict(total=total,verdicts=dict(counts),prefilter_UNSAT=sum(r.get('prefilter',{}).get('status')=='UNSAT' for r in done),full_calls=sum('full' in r for r in done))
    return stats

def save(rows,schedule,status):
    p=G/'outputs/MENU_ROWS1178.json';write(p,rows)
    stats=summary(rows,schedule)
    real=stats['real'];decoy=stats['decoy']
    real_sat=real['verdicts'].get('SAT',0);decoy_sat=decoy['verdicts'].get('SAT',0)
    rn=real['total']-real['verdicts'].get('UNRUN',0);dn=decoy['total']-decoy['verdicts'].get('UNRUN',0)
    rates=dict(real=real_sat/rn if rn else None,decoy=decoy_sat/dn if dn else None)
    excess=rates['real']>rates['decoy'] if rn and dn else None
    write(R/'EYE_MENU1178.json',dict(status=status,arms=stats,bulk=pin(p),completed_SAT_rates=rates,MENU_EXCESS=excess,excess_rule='Real-menu completed SAT rate above equal declared decoy-arm rate is MENU_EXCESS only, never plaintext evidence; incomplete arms and completed denominators disclosed',read_every_returned_decryption=True))

def main():
    global filter_batch,setup_filter
    clock('stage4_start');check_pins();gate=read(R/'OWNER_GATE1178.json');assert gate['status'].startswith('PASS')
    pilot=read(R/'MENU_PILOT1178.json')
    if pilot.get('version')==2:
        import pg1178_filter_v2 as active_filter
        filter_batch=active_filter.filter_batch;setup_filter=active_filter.setup_filter
    if gate['rung']!='R' and pilot['menu_size']==0:
        # The required512parent entries alone exceed45minutes at the measured
        # survivor rate. Zero is not a feasible prefix; do not quietly shrink
        # the required parent arm or run a differently budgeted Eye menu.
        arms,stats=menu_entries(gate['rung']);m=min(len(arms['real']),len(arms['decoy']))
        draft=dict(real=arms['real'][:m],decoy=arms['decoy'][:m],parent=read(ROOT/pilot['selected']['path'])['parent'])
        write(G/'menu/REQUEST_SELECTION1178.json',draft)
        freeze=dict(route='NO_FEASIBLE_45MIN_MENU',gate=pin(R/'OWNER_GATE1178.json'),pilot=pin(R/'MENU_PILOT1178.json'),menu_size=0,positive_prefix_feasible=False,required_parent_entries=512,forecast_parent_only_seconds=pilot['forecast_wall_seconds'],per_survivor_full_cap=600,prefilter=pilot.get('prefilter_build'),permission='No Eye import or crib call in this route. StageF requires its separate pushed freeze.',packet_sha256=PACKET_SHA)
        write(R/'FREEZE1178.json',freeze)
        result=dict(status='UNRUN_TIME_LIMIT_NO_FEASIBLE_PREFIX',arms={a:dict(total=(m if a in ('real','decoy') else 256),verdicts=dict(UNRUN=m if a in ('real','decoy') else 256),prefilter_UNSAT=0,full_calls=0) for a in ('real','decoy','parent0','parent1')},executed_menu_size=0,draft_only=True,MENU_EXCESS=None,read_every_returned_decryption=True,Eye_imports=0,blocker='The measured prefilter survivor rate makes the mandatory512parent-null menu entries alone exceed the fixed45minute menu budget; no positive ordered prefix can satisfy the sizing rule.')
        write(R/'EYE_MENU1178.json',result)
        write(R/'REQUEST_DRAFT_1178_READY.json',dict(status='UNSUBMITTED_BUDGET_INFEASIBLE',submitted=False,owner='Lane3 owns submission',rung=gate['rung'],menu_size=m,decoys=m,parent_entries_each=256,selection=pin(G/'menu/REQUEST_SELECTION1178.json'),pilot=pin(R/'MENU_PILOT1178.json'),forecast_seconds=(2*m+512)*(pilot['per_entry_seconds']+pilot['survivor_rate']*pilot['measured_full_survivor_seconds'])/2+15,full_cap=600,prefilter_cap=15,rule='Draft only. Mandatory512parent entries make45minute execution infeasible. Do not submit without an independently authorized sufficient long-job budget or a freshly calibrated stronger sound filter.'))
        clock('stage4_budget_infeasible',forecast_parent_only_seconds=pilot['forecast_wall_seconds']);checkpoint('FREEZE1178 no feasible45minute prefix unsubmitted draft no Eye access');return
    fp=R/'FREEZE1178.json';resume='--resume' in sys.argv
    if not resume:
        assert not fp.exists()
        pilot=read(R/'MENU_PILOT1178.json');rung=gate['rung']
        deadline=min(dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=2700),START+dt.timedelta(seconds=11100))
        freeze=dict(design='POLEFIX17',rung=rung,route='SINGLE_R_DECODE' if rung=='R' else 'LITERAL_MENU',packet_sha256=PACKET_SHA,framing='933/959, first symbol dropped, nine reset bodies',previously_exposed='All9lengths/openings/copy patterns/no-doubles already known; no held-out body claim',unexamined_prediction='Does a frozen gated first-witness POLEFIX17 decode yield readable full bodies? Equal literal decoys and two parent menus calibrate menu SAT counts.',gate=pin(R/'OWNER_GATE1178.json'),pins=pin(R/'PINS1178.json'),R_cap=1800,full_call_cap=600,prefilter_cap=15,prefilter_no_branching=True,prefilter=pilot.get('prefilter_build',pin(R/'PREFILTER_BUILD1178.json')) if rung!='R' else None,menu_size=pilot['menu_size'],selected=pilot.get('selected'),parent_seeds=[1178300000,1178300001],parent_entries_each=256 if rung!='R' else 0,detector=detector_ready(),order='Sort (index+.5)/arm_length, ties real,decoy,parent0,parent1; real and equal decoys interleaved throughout; root propagation in ordered64-entry batches, full survivors in that order, at most2workers',wall_deadline=deadline.isoformat(),budget_rule='Measured45minute menu sizing; submit full calls only while their equal600s cap fits the frozen wall deadline. Remaining entries explicitly UNRUN; do not submit a long job.',readability='Read every returned decryption. Any Eye SAT stops new scheduling for executor review; resume within unchanged freeze only after an unreadable disposition. Readable text stops the campaign.',scripts=[pin(p) for p in sorted((ROOT/'scripts').glob('pg1178_*')) if p.suffix in ('.py','.cpp')])
        write(fp,freeze);commit=checkpoint('FREEZE1178 gated run before single Eye packet import')
        write(R/'FREEZE_COMMIT1178.json',dict(commit=commit))
    else:freeze=read(fp);commit=read(R/'FREEZE_COMMIT1178.json')['commit']
    ct=import_once('stage4',commit)
    if freeze['rung']=='R':
        o,r=call(dict(name='POLEFIX17',ct=ct),'eye_gated_R',1800)
        text=returned_text(o,r,'real','eye_gated_R')
        write(R/'EYE_R1178.json',dict(result=r,returned_text=bool(text)))
        clock('stage4_complete',status=r['status']);checkpoint('stage4 single frozen R decode');return
    deadline=dt.datetime.fromisoformat(freeze['wall_deadline'])
    runsfile=R/'MENU_RUNS1178.json';runs=read(runsfile) if runsfile.exists() else []
    runid=len(runs);runs.append(dict(run=runid,resume=resume,utc=dt.datetime.now(dt.timezone.utc).isoformat()));write(runsfile,runs)
    selected=read(ROOT/freeze['selected']['path']);assert pin(ROOT/freeze['selected']['path'])==freeze['selected']
    if not resume:
        parents=strict_parents(ct,freeze['parent_seeds'],'menu')
        schedule=[]
        for arm,entries in [('real',selected['real']),('decoy',selected['decoy']),('parent0',selected['parent']),('parent1',selected['parent'])]:
            for i,e in enumerate(entries):schedule.append(dict(arm=arm,index=i,entry=e,priority=(i+.5)/len(entries)))
        rank={a:i for i,a in enumerate(('real','decoy','parent0','parent1'))};schedule.sort(key=lambda e:(e['priority'],rank[e['arm']]))
        write(G/'menu/SCHEDULE1178.json',schedule);rows=[]
    else:
        parents=[read(G/f'inputs/menu_{i}.json')['ct'] for i in range(2)]
        schedule=read(G/'menu/SCHEDULE1178.json');rows=read(G/'outputs/MENU_ROWS1178.json')
        assert not (R/'READABLE1178.json').exists()
    packets=dict(real=ct,decoy=ct,parent0=parents[0],parent1=parents[1]);bases={}
    for kind,a in [('eye',ct),('parent0',parents[0]),('parent1',parents[1])]:
        p=G/'menu'/f'menu_{kind}.base.bin'
        bases[kind]=p if resume and p.exists() else setup_filter(a,'menu_'+kind)[0]
    done={(r['arm'],r['index']) for r in rows};pending=[e for e in schedule if (e['arm'],e['index']) not in done]
    stop=False
    for offset in range(0,len(pending),64):
        clock('stage4_batch_before',offset=offset,remaining_seconds=(deadline-dt.datetime.now(dt.timezone.utc)).total_seconds())
        if (deadline-dt.datetime.now(dt.timezone.utc)).total_seconds()<60:break
        batch=pending[offset:offset+64];groups=[]
        for arm in ('real','decoy','parent0','parent1'):
            es=[e for e in batch if e['arm']==arm]
            if es:groups.append((arm,es))
        filtered={}
        with ThreadPoolExecutor(max_workers=2) as pool:
            futures=[]
            for arm,es in groups:
                key='eye' if arm in ('real','decoy') else arm
                tag=f'menu_filter_run{runid}_{offset}_{arm}'
                futures.append((arm,es,pool.submit(filter_batch,packets[arm],[e['entry'] for e in es],tag,15,bases[key])))
            for arm,es,f in futures:
                fs,mon=f.result()
                for e,r in zip(es,fs):filtered[(arm,e['index'])]=(r,mon)
        survivors=[]
        for e in batch:
            f,mon=filtered[(e['arm'],e['index'])]
            r=dict(arm=e['arm'],index=e['index'],id=e['entry']['id'],prefilter=f,filter_receipt=mon['output'])
            if f['status']=='UNSAT':r['status']='UNSAT';rows.append(r)
            else:survivors.append((e,r))
        save(rows,schedule,'RUNNING')
        for j in range(0,len(survivors),2):
            if (deadline-dt.datetime.now(dt.timezone.utc)).total_seconds()<615:break
            pair=survivors[j:j+2]
            calls=pair_calls([dict(name='POLEFIX17',ct=packets[e['arm']],crib=e['entry']['crib']) for e,r in pair],[f'menu_full_{e["arm"]}_{e["index"]}' for e,r in pair],600)
            for (e,r),(o,full) in zip(pair,calls):
                r.update(status=o['status'],full=full);rows.append(r)
                returned_text(o,full,e['arm'],f'{e["arm"]}_{e["index"]}')
                if o['status']=='SAT' and e['arm'] in ('real','decoy'):stop=True
            save(rows,schedule,'TEXT_REVIEW_STOP' if stop else 'RUNNING')
            if stop:break
        if stop:break
    status='TEXT_REVIEW_STOP' if stop else 'COMPLETE' if len(rows)==len(schedule) else 'UNRUN_TIME_LIMIT'
    save(rows,schedule,status)
    if len(rows)<len(schedule):
        write(R/'REQUEST_DRAFT_1178_READY.json',dict(status='UNSUBMITTED',submitted=False,owner='Lane3 owns submission',freeze=pin(fp),schedule=pin(G/'menu/SCHEDULE1178.json'),completed=pin(G/'outputs/MENU_ROWS1178.json'),unrun=len(schedule)-len(rows),rule='Continue only remaining frozen entries under unchanged decoder/cribs/caps; no job submitted by lane2'))
    clock('stage4_complete',status=status,counts=summary(rows,schedule));checkpoint('stage4 frozen equal menu decoy and parent arms '+status)
if __name__=='__main__':main()
