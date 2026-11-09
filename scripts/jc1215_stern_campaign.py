"""Run the sealed design-legal contrast panel, with no Eye fits."""
from jc1215_engine import *
def campaign(name='M1_STERN17'):
    clock('stage3_contrasts_'+name);watch(True);publication()
    from jc1215_models import valid
    from jc1215_verify import verify
    f=read(R/f'CONTRAST_FREEZE1215_{name}.json');rows=[];started=time.monotonic()
    for row in f['packets']:
        cap=row['cap'];tag=row['tag'];spec=read(ROOT/row['input']['path']);assert pin(ROOT/row['input']['path'])==row['input']
        existing=(R/f'SEAL_{tag}.json').exists()
        if not existing and (time.monotonic()-started+cap>6000 or (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()<cap+RESERVE+10):
            rows.append(dict(tag=tag,status='NOT_RUN_TIME',reason='Complete frozen1800s call does not fit stage100min envelope or task closeout reserve'));continue
        o=call(spec,cap,tag)
        r=dict(tag=tag,status=o['status'],seconds=o.get('seconds'),features=row['features'],counters={k:o.get(k) for k in ['global_settings','prefilter_tested','prefilter_rejected','relaxation_survivors','nodes','branches','solved_horizon']})
        if o['status']=='SAT':
            valid(o,spec['config'],spec['ct']);assert verify(o,spec['config'],spec['ct'])==1027
            answer=read(ROOT/row['answer']['path']);assert pin(ROOT/row['answer']['path'])==row['answer']
            correct=sum(x==y for a,b in zip(o['plaintext'],answer['plaintext']) for x,y in zip(a,b))
            r.update(root_passed=True,depth=1027,all_nine_reencrypted=True,raw_correct_characters=correct,total_characters=1027)
        elif o['status']=='UNSAT':
            r.update(FAILED_CONTROL=True,root_passed=False);rows.append(r);dump('FAILED_CONTROL1215',dict(utc=utc(),row=r,reason='Completed UNSAT contradicts a certified legal physical puzzle witness; stop Eye-meaning claims'));break
        else:
            # The frozen binary has no max-depth counter. Record a separate
            # observational replay under the same1800s cap if time permits;
            # it cannot replace or regrade the frozen CAPPED verdict.
            r.update(root_passed=None,depth=None,depth_reason='Frozen binary does not emit maximum depth')
            remaining=(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()
            if remaining>60+RESERVE+10 and time.monotonic()-started+60<6000:
                d=call(spec,60,tag+'_DEPTH60',True);r['depth_replay']={k:d.get(k) for k in ['status','max_cell_depth','exact_entries','nodes','branches','global_settings']};r['depth']=d.get('max_cell_depth');r['depth_scope']='Separate60s observational replay; original frozen CAPPED output omits maximum depth and remains UNKNOWN'
        rows.append(r)
        completed=len(rows)==4;passed=all(z['status']=='SAT' or (z['status']=='CAPPED' and z.get('depth') is not None) for z in rows)
        verdict='FAILED_CONTROL' if any(z.get('FAILED_CONTROL') for z in rows) else 'YES' if completed and all(z.get('root_passed') for z in rows) else 'UNRESOLVED'
        if verdict=='YES':verdict='PENDING_EYE_VERDICT'
        dump('EYE_CONTRAST1215_'+name,dict(utc=utc(),rows=rows,expected=4,diagnostic_success=completed and passed,EYE_CONTRAST1215=verdict,owner_gate_credit=False,Eye_bytes_opened=0,claim='Design-legal opening/length controls contrast the existing Eye/parent root verdicts; no wider cipher-family exclusion.'))
        dump('EYE_CONTRAST1215',dict(utc=utc(),primary_design='M1_BEATTY17',designs={p.stem:dict(verdict=read(p)['EYE_CONTRAST1215'],receipt=pin(p)) for p in sorted(R.glob('EYE_CONTRAST1215_M1_*.json'))},Eye_bytes_opened=0))
    clock('stage3_complete_'+name);checkpoint('frozen '+name+' legal contrast panel verdicts')
if __name__=='__main__':campaign(sys.argv[1] if len(sys.argv)>1 else 'M1_STERN17')
