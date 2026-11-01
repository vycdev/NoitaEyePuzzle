"""Frozen conservative fees; actual elapsed/CPU and exceptions persist finally."""
import contextlib
import hashlib
import json
import os
import resource
import signal
import time
from pathlib import Path

ROOT=Path(__file__).resolve().parent
START='2026-11-01T22:27:15Z'
FIELDS=('occurrences','coordinates','scalar_visits','bytes','cpu')
# Every entry is charged in FULL at entry, including a failed stage. No refund.
FEES={
 'prepare':(1500,250000,100000,1000000,2),
 'physical':(1500,1000000,200000,2000000,3),
 'inverse':(2500,1500000,200000,2000000,3),
 'observer':(1500,750000,300000,2000000,3),
 'graph':(10000,2000000,500000,3000000,5),
 'report':(500,100000,1000000,6000000,2),
 'parser':(500,100000,1800000,10000000,2),
 'checker':(14000,2000000,2200000,12000000,6),
 'witness':(500,100000,1600000,10000000,1),
 'seal':(500,200000,1300000,12000000,3),
}
FIXED=(500000,20000000,50000000,500000000,500)
LIMIT=(2000000,160000000,200000000,2000000000,1200)

def now():return time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())
def canonical(x):return (json.dumps(x,sort_keys=True,separators=(',',':'))+'\n').encode()
def write(path,obj):Path(path).write_bytes(canonical(obj))
def digest(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def scalar_count(x):
    if isinstance(x,dict):return 1+sum(1+scalar_count(v) for v in x.values())
    if isinstance(x,list):return 1+sum(scalar_count(v) for v in x)
    return 1

def entry():
    import faulthandler
    faulthandler.enable()
    for timer in (signal.ITIMER_REAL,signal.ITIMER_VIRTUAL,signal.ITIMER_PROF):signal.setitimer(timer,0)
    for k in list(os.environ):
        if k.startswith('OWN_') and ('TIMER' in k or 'DEADLINE' in k):os.environ.pop(k)
    print('ENTRY',now(),flush=True)

def clock(stage):
    stamp=now();start=time.strptime(START,'%Y-%m-%dT%H:%M:%SZ')
    import calendar
    elapsed=time.time()-calendar.timegm(start)
    with (ROOT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':stamp,'awake_seconds':elapsed})+'\n')
    if elapsed>9000 and not stage.startswith('delivery'):raise RuntimeError('science cutoff; final30min reserved')
    return stamp

class Meter:
    def __init__(self,label):self.label=label;self.records=[]
    @contextlib.contextmanager
    def stage(self,name):
        before=time.process_time();clock(self.label+':before:'+name)
        rec={'component':name,'charged':dict(zip(FIELDS,FEES[name])),'start':now(),'status':'ENTERED'}
        self.records.append(rec)
        try:
            yield rec
            rec['status']='COMPLETE'
        except BaseException as e:
            rec['status']='FAILED';rec['error']=repr(e);raise
        finally:
            rec['measured_cpu']=time.process_time()-before;rec['end']=now()
            write(ROOT/'generated'/self.label/'meters.json',self.records)
            if rec['measured_cpu']>FEES[name][-1]:raise RuntimeError('component CPU exceeded '+name)
            clock(self.label+':checkpoint:'+name)

def totals(equivalents):
    return [FIXED[i]+equivalents*sum(v[i] for v in FEES.values()) for i in range(5)]
