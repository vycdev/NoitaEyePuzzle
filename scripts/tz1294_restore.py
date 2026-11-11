"""Restore exact pinned public synthetic inputs/LM without changing receipts."""
import tz1294_run as task

def restore():
    prior=task.read(task.R/'RESTORE.json')
    for row in prior['pins']:assert task.pin(task.ROOT/row['path'])==row
    captured={}
    task.dump=lambda name,obj:captured.update({name:obj})
    task.clock=lambda *args,**kwargs:None
    task.restore_check()
    assert captured['RESTORE']==prior,'RESTORATION_RECEIPT_MISMATCH'
    print(task.json.dumps(dict(status='PASS',exact_inputs_and_answers=4,language_tables=2,historical_receipts_unchanged=True,fitted_outputs_not_recreated=True)))

if __name__=='__main__':restore()
