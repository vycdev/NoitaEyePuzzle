"""Owned JSON/decision -> final report/parser -> separate validator."""
import hashlib
import json
import primary
import independent

def dump(o): return json.dumps(o,sort_keys=True,separators=(',',':'))

def render(o):
    return dump(dict(status=o['status'],semantic_sha256=hashlib.sha256(dump(o).encode()).hexdigest(),values=o['values']))

def route(k,f,fault=None,names=None,mutation=None,report_mutation=None):
    obj=primary.case(k,f,fault,names)
    if mutation: mutation(obj)
    report=render(obj)
    if report_mutation: report=report_mutation(report)
    try:
        independent.validate_case(obj,report)
        decision='EXACT'
    except (ValueError,KeyError,IndexError,TypeError): decision='FAILED_CONTROL'
    return dict(decision=decision,semantic=obj,report=report,final_report=dump(dict(decision=decision)))

def row_report(obj):
    return dump(dict(id=obj['id'],status=obj['status'],pairs=len(obj['outcomes']),
                     suffix_iso=sum(v[0] for v in obj['outcomes']),tail_iso=sum(v[1] for v in obj['outcomes']),
                     semantic_sha256=hashlib.sha256(dump(obj).encode()).hexdigest()))
