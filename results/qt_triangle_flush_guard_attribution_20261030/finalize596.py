#!/usr/bin/env python3
"""Finalizer must not turn empty or failed inputs into a scientific verdict."""
import json,sys

def finalize(rows, failure=None):
    if failure:return {'status':'FAILED_CONTROL','reason':failure,'rows':0}
    if not rows:return {'status':'EMPTY_DATA','rows':0}
    if any(not r.get('baseline_ok',False) for r in rows):return {'status':'COUNTER_DISCREPANCY','rows':len(rows)}
    return {'status':'PENDING_ATTRIBUTION','rows':len(rows)}
if __name__=='__main__':
    assert finalize([])['status']=='EMPTY_DATA'
    assert finalize([], 'fixture failure')['status']=='FAILED_CONTROL'
    assert finalize([{'baseline_ok':False}])['status']=='COUNTER_DISCREPANCY'
    assert finalize([{'baseline_ok':True}])['status']=='PENDING_ATTRIBUTION'
    assert json.loads(json.dumps(finalize([])))==finalize([])
    print(json.dumps({'empty':finalize([]),'failure':finalize([], 'fixture failure'),'mismatch':finalize([{'baseline_ok':False}]),'success':finalize([{'baseline_ok':True}])},sort_keys=True))
