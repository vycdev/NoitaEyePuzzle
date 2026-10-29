#!/usr/bin/env python3
"""Complete census exporter: extend frozen independent step-233 writer with calibration fields."""
import bisect,json,sys
from pathlib import Path
from pipeline import run,load
from redteam import write
out=Path(sys.argv[1]);o=run(out,pilot=(len(sys.argv)>2 and sys.argv[2]=='pilot'));sp,train,cal,arms=load();ordered=sorted(o['calibration']);records=[]
for uid,raw,s in zip(sp['calibration'],cal,o['calibration']):
 num=1+len(ordered)-bisect.bisect_left(ordered,s);den=len(ordered)+1
 records.append({'id':uid,'raw':raw,'score':s,'numerator_inclusive_self':num,'denominator':den,'decision_descriptive':num/den<=.01,'ties':bisect.bisect_right(ordered,s)-bisect.bisect_left(ordered,s),'threshold_distance':num/den-.01})
o['calibration_records']=records;o['calibration_self_rank_scope']='descriptive self-rank including the record; not a test p-value';write(out/'complete_census.json',o)
print('Complete export written:',len(records),'calibration and',sum(map(len,o['arms'].values())),'pilot rows')
