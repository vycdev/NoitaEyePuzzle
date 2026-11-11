"""Record strict outer caps and assemble all completed synthetic basin probes.

No solver is rerun. An outer-killed completion cannot receive key credit; its
already completed soft/round proposal remains the predeclared selection.
"""
from ta1302_run import *

def recover():
    clock('stage1_terminal_reconstruction')
    records=read(R/'PROBES.json')['rows']
    children=[json.loads(x) for x in (R/'CHILDREN.jsonl').read_text().splitlines()]
    assert collections.Counter(x['pid'] for x in children if x['event']=='launch')==collections.Counter(x['pid'] for x in children if x['event']=='reap')
    restored=[]
    for rec in records:
        tag=rec['tag'];gp=R/('GRADE_'+tag+'.json')
        if gp.exists():continue
        assert rec['side']==1
        reap=next(x for x in children if x['event']=='reap' and x['tag']==tag)
        assert reap['returncode']==-9 and 300<=reap['seconds']<302
        op=G/'outputs'/(tag+'.json');assert not op.exists()
        rounding=read(str(op)+'.round.json');soft=read(str(op)+'.soft.json')
        assert soft['seconds']<122
        out=dict(status='CAPPED',reason='STRICT_OUTER_300S_TIMEOUT',complete=False,keys=[],seconds=300.,outer_wall_including_kill_reap_seconds=reap['seconds'],
          rounding=rounding,soft=soft,origin='Terminal watchdog reconstruction; no completed exact-solver output or key exists.')
        write(op,out)
        dump('SEAL_'+tag,dict(utc=utc(),output=pin(op),seconds=reap['seconds'],log=pin(op.with_suffix('.log')),
          origin=out['origin'],source_pins=[pin(Path(str(op)+suffix)) for suffix in ('.round.json','.soft.json','.progress.json')]))
        p=read(G/'inputs'/(tag+'.json'));a=read(G/'answers'/(rec['case']+'.json'));key=dict(q=p['fixed_q'],T=rounding['best_T'])
        row=dict(**rec,seconds=300.,outer_wall_including_kill_reap_seconds=reap['seconds'],status=out['status'],reason=out['reason'],soft_seconds=soft['seconds'],soft_iterations=soft['iterations'],**grade(p,key,a))
        assert not row['certificate']
        row.update(input_fraction=(59-rec['level'])/59,output_fraction=(row['moves_correct']-1)/26)
        row['fraction_gain']=row['output_fraction']-row['input_fraction']
        row['top8_original_move_covered']=sum(any(c['row']==a['key']['T'][int(j)] for c in cs) for j,cs in rounding['top_choices'].items())
        dump('GRADE_'+tag,dict(graded_utc=utc(),row=row));restored.append(tag)
    rows=[read(R/('GRADE_'+r['tag']+'.json'))['row'] for r in records];rows.sort(key=lambda r:r['tag'])
    if (R/'STAGE1_PROGRESS.json').exists():shutil.copyfile(R/'STAGE1_PROGRESS.json',G/'STAGE1_PROGRESS_before_terminal_reconstruction.json')
    dump('STAGE1_PROGRESS',dict(utc=utc(),completed=len(rows),total=len(records),rows=rows))
    result=decision(rows);dump('STAGE1',result)
    dump('TERMINAL_RECONSTRUCTION',dict(utc=utc(),solver_calls=0,reconstructed_outer_caps=restored,selected_rule='Unchanged predeclared top-ranked rounded proposal; all killed exact searches receive CAPPED and zero key credit.',
      controller='ThreadPool coordinator awaited its final children on the first TimeoutExpired, then exits with that exception. Each independent worker already sealed/graded its completed call; aggregate rebuilt only after every child was reaped.',rows=len(rows)))
    checkpoint('stage1');print('RECONSTRUCTED',restored,'STAGE1_ALLOWS_STAGE2',result['allows_stage2'])

if __name__=='__main__':recover()
