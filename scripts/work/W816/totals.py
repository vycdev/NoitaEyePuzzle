"""Check compact receipts. CPU by route, common costs charged to both."""
from pathlib import Path
from collections import Counter
import json
from math import comb

root=Path(__file__).resolve().parents[3]
out=root/'results/work/W816'
def load(name):
    return json.loads((out/(name+'.json')).read_text())

def include(timing,job,part,common=0,a=0,b=0):
    row=timing[part].setdefault(job,[0.,0.])
    row[0]+=common+a;row[1]+=common+b

def summarize():
    t=dict(eyes={},null={})
    m=load('main')
    assert len(m['rejected'])==36
    for part,values in m['cpu'].items():include(t,'main',part,*values)
    for name,value in load('compact').items():
        include(t,'compact','eyes' if name=='eyes' else 'null',value['cpu'])
    include(t,'compact','null',35)
    for job in ['residual','lags']:
        result=load(job)
        for name,values in result['cpu'].items():
            include(t,job,'eyes' if name=='eyes' else 'null',*values)
    results={}
    for job in ['columns','clock','phases']:
        z=load(job)
        if job=='phases':
            rows={**z['eyes']['packets'],**z['null']['packets']}
            for part in t:include(t,job,part,*z[part]['cpu'])
            extra=load('finish_controls')['phases']
        else:
            rows=z['packets']
            for part,tag in [('null','H7'),('eyes','eyes')]:
                include(t,job,part,0,*z['cpu'][tag][1:])
            more=load('retry')[job]
            include(t,job,'null',more['cpu'])
            extra=more['rows']
        for name,q in extra:
            include(t,job,'null',q['cpu'])
            index=next(i for i,row in enumerate(rows[name]) if row['cid']==q['cid'])
            rows[name][index]=q
        counts={part:Counter() for part in t}
        for name,packet in rows.items():
            for row in packet:
                assert row['requested']==row['count'] and not row['unknown'] and not row['yes']
                assert row['nodes']==row['checked']
                counts['eyes' if name=='eyes' else 'null'].update({k:row[k] for k in
                    ('count','barred','reset','local','proof','branched','nodes')})
        results[job]=counts
    for job in ['omissions','digits']:
        s=load(job)
        for part in t:
            costs=s[part]['cpu'] if job=='omissions' else s[part]['turns'][-1][2:]
            include(t,job,part,*costs)
    for name,cid,removed,q in load('finish_omit')['cases']:
        include(t,'omissions','eyes' if name=='eyes' else 'null',q['cpu'])
        assert q['proof']==1
    for name,record in load('bias')['packets'].items():
        part='eyes' if name=='eyes' else 'null'
        costs=[sum(z[k][i]['cpu'] for z in record['records'] for k in ('local','limited') if k in z)
               for i in range(2)]
        include(t,'bias',part,record['python'],*costs)
    for part in t:
        if (out/('bias_'+part+'.json')).exists():
            v=load('bias_'+part)
            include(t,'biasrun',part,*v['cpu'])
            summed=Counter()
            for name,cid,start,z in v['cases']:
                for k,r in z['width'].items():summed.update(r)
            results['bias_'+part]=summed
    if (out/'proof.json').exists():include(t,'proof','eyes',load('proof')['cpu'])
    return t,results

def detail(t):
    for part in t:
        include(t,'delays',part,*load('delays')[part]['cpu'])
    redo=load('delayfinish')
    include(t,'delays','null',redo['cpu']+sum(x['cpu'] for name,cid,x in redo['retries']))
    finish=load('biasfinish')
    for key in ('localcpu','cpu'):include(t,'biasfinish','null',*finish[key])
    for name,x in load('opening')['packets'].items():
        costs=[sum(z[k][i]['cpu'] for z in x['records'] for k in ('local','limited') if k in z)
               for i in range(2)]
        include(t,'opening','eyes' if name=='eyes' else 'null',x['python'],*costs)
    for z in load('quick')['compare']:include(t,'quick','eyes',z['cpu'][-1])
    for prefix in ('open_small','open_13','open_23','openfinish','open_null','openrest'):
        if (out/(prefix+'.json')).exists():
            v=load(prefix)
            include(t,prefix,'null' if prefix in ('openfinish','open_null') else 'eyes',*v['cpu'])

def combine(local,part,files,extra=(),earlier=0):
    packets=load(local)['packets']
    expected={}
    histogram=Counter()
    for name,record in packets.items():
        if (name=='eyes')!=(part=='eyes'):continue
        for row in record['records']:
            a,b=row.get('limited',row['local'])
            assert a['complete'] and b['complete'] and a['counts']==b['counts'] and a['checksum']==b['checksum']
            for k,n in enumerate(a['counts'],1):
                expected[name,row['cid'],k]=n
                histogram[k]+=n
    proved=Counter()
    totals=Counter()
    misses=Counter()
    for filename in list(files)+list(extra):
        if not (out/(filename+'.json')).exists():continue
        s=load(filename)
        for name,cid,k,z in s['retries' if filename in extra else 'cases']:
            for key,info in z['width'].items():
                ident=(name,cid,int(key))
                assert (name=='eyes')==(part=='eyes')
                assert info['done']==info['proof']+info['unknown']+info['yes']
                assert not info['yes']
                assert info['done']<=info['total']<=expected[ident]
                if filename not in extra:
                    assert info['total']==expected[ident] and ident not in proved
                proved[ident]+=info['proof']
                assert proved[ident]<=expected[ident]
                if not info['unknown']:assert info['nodes']==info['verified']
                totals.update(info)
    for ident,num in expected.items():
        if ident[-1]>earlier:misses[ident[-1]]+=num-proved[ident]
    return histogram,totals,misses

def complete_report():
    t,c=summarize()
    detail(t)
    for part in t:
        print(part,{job:[round(v,3) for v in x] for job,x in t[part].items()})
        print('budget',list(map(sum,zip(*t[part].values()))))
    for part in t:
        print('biased',part,combine('bias',part,['bias_'+part],['biasfinish'] if part=='null' else [],2))
        print('opening',part,combine('opening',part,['open_null'] if part=='null' else ['open_small','open_13','open_23'],
                                   ['openfinish'] if part=='null' else ['openrest']))

if __name__=='__main__':
    complete_report()
