"""Full W783 screen. Counts are per declaration unless labelled otherwise."""
from core import *
import struct
import time
from collections import Counter
import csv

RECORD = struct.Struct('='+'H'*(6+2*len(SPANS)))
NCOLS = len(SPANS)
FULL = (1<<NCOLS)-1

def identity(rows,decks):
    data = {}
    for stop,start in it.product(STOPS,(1,3)):
        bar = s.first_prev(decks[stop],start)
        z = [row[start:] for row in rows]
        bad = sum(x==y for r in z for x,y in zip(r,[bar]+r))
        counts = conflicts(z,start)
        data[f'{stop}/{start}'] = [bad,sum(counts[::2]),sum(counts[1::2])]
    return data

def group(lib,rows,B,setting,count=4096,begin=0):
    stop,start,width,typ = setting
    raw = ct.create_string_buffer(count*RECORD.size)
    rc = lib.scan(stop,start,width,typ,begin,count,bytes(B),bytes(map(len,rows)),flat(rows),raw,None)
    if rc!=count:
        assert width==82 and rc<0 and any(r[start]==s.first_prev(B,start) for r in rows)
        return None
    return raw.raw

def span_summary():
    return dict(pass_count=[0]*NCOLS,left=[0]*NCOLS,right=[0]*NCOLS,
                first=[0]*NCOLS,omit=[0]*NCOLS,fail_hist=[0]*(NCOLS+1),
                min_conflicts=None,masks=0,all_pass=0)

def add_summary(a,b):
    for k,item in b.items():
        if isinstance(item,list):
            a[k]=[x+y for x,y in zip(a[k],item)]
        elif k=='min_conflicts':
            if item is not None and (a[k] is None or item<a[k]):
                a[k]=item
        else:
            a[k]+=item

def full_cell(records,valid_only):
    a=span_summary()
    if records is None:
        return a
    for bad,j,r,l,h,k,*counts in RECORD.iter_unpack(records):
        if valid_only and bad:
            continue
        a['masks']+=1
        val=sum(counts)
        if a['min_conflicts'] is None or val<a['min_conflicts']:
            a['min_conflicts']=val
        if r:
            a['first'][r-1]+=1
        fails=0
        for i,(left,right) in enumerate(zip(counts[::2],counts[1::2])):
            a['left'][i]+=left
            a['right'][i]+=right
            if left or right:
                fails+=1
            else:
                a['pass_count'][i]+=1
        assert (r==0)==(fails==0)
        a['fail_hist'][fails]+=1
        if fails==0:
            a['all_pass']+=1
        if fails==1:
            a['omit'][r-1]+=1
    a['omit']=[n+a['all_pass'] for n in a['omit']]
    return a

def scan_packet(lib,tag,rows,decks,keep=False):
    tic=time.monotonic()
    n=4096
    cells=[]
    totals={str(width):{k:span_summary() for k in ('all','legal')} for width in [82,83]}
    certificates=[]
    for stop,start,width,typ in FAMILIES:
        setting=[stop,start,width,typ]
        raw=group(lib,rows,decks[stop],setting,n)
        row=dict(stop=stop,frame=start,width=width,schedule=TYPES[typ],n=n)
        if raw is None:
            row.update(invalid_print=n)
        else:
            legal=passed=copy_pass=double_total=0
            min_bad=NCOLS+1
            first_bad=Counter()
            for bad,where,idx,j,i,d,*cc in RECORD.iter_unpack(raw):
                legal+=bad==0
                passed+=bad==0 and idx==0
                copy_pass+=idx==0
                double_total+=bad
                if bad:
                    first_bad[where]+=1
                elif not keep:
                    min_bad=min(min_bad,sum(bool(u or v) for u,v in zip(cc[::2],cc[1::2])))
            row.update(legal=legal,passes=passed,copies_only=copy_pass,double_total=double_total,
                       first_double_min=min(first_bad,default=None))
            if keep:
                a=full_cell(raw,False)
                b=full_cell(raw,True) if width==83 else a
                assert (b['all_pass'],a['all_pass'],b['masks'])==(passed,copy_pass,legal)
                for key,val in [('all',a),('legal',b)]:
                    add_summary(totals[str(width)][key],val)
                row.update(all=a,valid=b,sha256=hashlib.sha256(raw).hexdigest(),
                           zero=list(RECORD.unpack_from(raw)),first_double_hist=dict(first_bad))
                for ix,(bad,where,r,j,i,d,*counts) in enumerate(RECORD.iter_unpack(raw)):
                    if r:
                        assert counts[(r-1)*2+d-1]>0 and i<j
                    certificates.append((bad,where,r,j,i,d))
            else:
                row.update(min_bad_stretches=min_bad if legal else None)
        cells.append(row)
    data=dict(packet=tag,identity=identity(rows,decks),cells=cells,seconds=time.monotonic()-tic)
    if keep:
        data.update(totals=totals,raw_c_spans=SPANS,first_sha256=hashlib.sha256(
                    b''.join(struct.pack('=6H',*f) for f in certificates)).hexdigest())
    print(tag, 's',round(data['seconds'],3),'legal',sum(r.get('legal',0) for r in cells),
          'passes',sum(r.get('passes',0) for r in cells),'copies',sum(r.get('copies_only',0) for r in cells),flush=True)
    return data

def run():
    controls=json.loads((OUT/'controls.json').read_text())
    assert len(controls['plants'])==96 and all(not any(row[-2]) for row in controls['plants'])
    assert len(controls['forks'])==8 and all(c['n']==2000 for c in controls['forks'])
    rows=inputs()
    lib=native()
    # Full menu on all nulls first.
    data=[scan_packet(lib,*case) for case in nulls(rows)]
    dump('nulls.json',data)
    result=scan_packet(lib,'eyes',rows,DECKS,True)
    dump('screen.json',result)
    print(json.dumps(result['totals'],indent=1))

if __name__=='__main__':
    run()
