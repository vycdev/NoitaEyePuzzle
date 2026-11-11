"""Restore TCBEAM inputs/tables without rerunning search or changing clocks.

Uses the exact public 1283 v2 bodies already verified by that task. If those
bodies are absent, first use its public-only tq1283_restore.py restoration.
Never creates or replaces fitted solver outputs or historical result receipts.
"""
import tb1291_run as task

def restore():
    prior=task.read(task.R/'RESTORE.json')
    for row in prior['pins']:
        assert task.pin(task.ROOT/row['path'])==row
    captured={}
    def capture(name,obj):captured[name]=obj
    task.dump=capture
    task.clock=lambda *args,**kwargs:None
    task.restore_check()
    now=captured['RESTORE']
    assert now==prior,'RESTORATION_RECEIPT_MISMATCH'
    print(task.json.dumps(dict(status='PASS',exact_inputs_and_answers=len(now['regenerated']),language_tables=2,historical_receipts_unchanged=True,fitted_outputs_not_recreated=True)))

if __name__=='__main__':restore()
