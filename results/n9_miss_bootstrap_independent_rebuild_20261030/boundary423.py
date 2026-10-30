#!/usr/bin/env python3
import pathlib,sys,hashlib
from rebuild423 import pool,bootstrap,classify,vectors,dump,load
p=pathlib.Path(sys.argv[1]);p.mkdir(parents=True,exist_ok=True)
t=bytes([0,1]*15);c={'tokens':t.hex(),'sha256':hashlib.sha256(t).hexdigest(),'source':'1','conditional':'1'}
empty=[{'seed':i,'draws':1,'classes':[]} for i in range(8)];dump(p/'empty_export.json',empty);e=pool(load(p/'empty_export.json'));dump(p/'empty_pool.json',e);assert bootstrap(e,None,vectors(8)) is None;lab=classify(8,False,0,False,False,False,None,None,None);assert lab=='DISCOVERY';(p/'empty_report.txt').write_text('DISCOVERY: empty catalogue; normalized masses and interval undefined.\n')
zero=[{'seed':i,'draws':0,'classes':[c]} for i in range(8)];z=pool(zero);assert not z['normalized_defined'] and z['selected'] is None
cases=[((8,True,6,True,False,True,1,1,0),'NOISE'),((8,True,7,True,False,True,1,1,0),'STABLE-INFORMATION'),((8,True,8,False,False,True,None,1,0),'UNRESOLVED'),((4,True,4,False,False,True,1,1,1),'UNRESOLVED'),((4,True,4,False,False,True,1,2,1),'INFORMATION'),((8,True,8,False,False,True,1,2,1),'STABLE-INFORMATION'),((8,False,8,True,True,True,1,2,1),'DISCOVERY')]
for args,expected in cases:assert classify(*args)==expected
dump(p/'boundary_report.json',{'cases':len(cases),'empty_label':lab,'zero_denominator_undefined':True})
