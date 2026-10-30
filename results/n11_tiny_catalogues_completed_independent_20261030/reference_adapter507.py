"""Post-seal plumbing for the isolated tiny producer function definitions.
This supplies three original common interfaces with owned stateless equivalents.
It changes no frozen enumeration, prior, source, comparator or decision rule.
"""
import argparse,json,sys,types
from pathlib import Path
import compare507
from core507 import ROOT,canon,digest,dump
_original=compare507.environment

def environment(dest):
    ns=_original(dest)
    ns['c'].canon=canon
    def split(flat,lengths):
        rows=[];at=0
        for length in lengths:rows.append(list(flat[at:at+length]));at+=length
        assert at==len(flat);return rows
    ns['c'].history().split=split
    module=types.ModuleType('solver270');module.aligned_distance=ns['aligned_distance']
    sys.modules['solver270']=module
    return ns
compare507.environment=environment

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=['compare','rebuild']);args=ap.parse_args()
    if args.stage=='compare':v=compare507.perform(ROOT/'generated/census',ROOT/'generated/comparison')
    else:
        from run507 import rebuild
        v=rebuild()
    print(json.dumps(v,indent=2))
