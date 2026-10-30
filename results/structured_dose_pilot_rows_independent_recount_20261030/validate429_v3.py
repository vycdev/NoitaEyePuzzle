#!/usr/bin/env python3
"""Exercise serialized inputs, actual reducers, comparison, reports and empty rebuild."""
import copy, hashlib, json, pathlib, shutil
import development429 as old
import recount429_v3 as r
ROOT=pathlib.Path(__file__).resolve().parent/'generated/v3/development'
def encoded(o):return json.dumps(o,sort_keys=True,separators=(',',':'))
def hashtext(s):return hashlib.sha256(s.encode()).hexdigest()
def write_envelope(p,o):
    payload=encoded(o);p.write_text(encoded({'payload':payload,'sha256':hashtext(payload)}))
def read_envelope(p):
    e=json.loads(p.read_text());assert e['sha256']==hashtext(e['payload']);return json.loads(e['payload'])
def fail(fn):
    try:fn()
    except (AssertionError,KeyError,ValueError):return
    raise AssertionError('undetected fault')
def edge(i,j,n,S):
    return {'i':i,'j':j,'start':0,'end':n,'other_start':0,'other_end':n,'offset':0,'length':n,'arrows':[list(v) for v in sorted(set(zip(S[i][:n],S[j][:n])))]}
def construct(n):
    S=[list(range(30)) for _ in range(3)];return S,[edge(0,1,n,S),edge(0,2,n,S),edge(1,2,n,S)]
def pipeline(path):
    data=read_envelope(path/'export.json');r.validate(data)
    for q in data:q['measurement']=r.measure(q)
    rows=r.summarize(data);report=r.prose(rows)
    write_envelope(path/'measurement.json',data);write_envelope(path/'rows.json',rows)
    (path/'report.txt').write_text(report);(path/'report.sha256').write_text(hashtext(report)+'\n')
    return data,rows,report
def check_projection(measured,producer):
    assert len(measured)==len(producer)
    for q,p in zip(measured,producer):
        assert all(q[k]==p[k] for k in ('id','trial','control','language'))
        coverage,errors=r.projection_compare(q['measurement'],p['measurement'])
        assert {'S2','E8','triangle_agreements','closure_status'}-set(coverage)<= {'closure_status'}
        assert not errors,errors

def check_report(path,expected):
    report=(path/'report.txt').read_text();assert hashtext(report)==(path/'report.sha256').read_text().strip() and report==expected

def run():
    old.run()
    # Geometry: offset closure, half-open shifted overlaps, repeated edge choices,
    # and overlap length independent of number of distinct labels.
    S=[[i%4 for i in range(40)] for _ in range(3)]
    def shift_edge(i,j,a,b,n):
        return dict(i=i,j=j,start=a,end=a+n,other_start=b,other_end=b+n,offset=b-a,length=n,arrows=[list(x) for x in sorted(set(zip(S[i][a:a+n],S[j][b:b+n])))])
    H=[shift_edge(0,1,0,4,24),shift_edge(1,2,4,8,20),shift_edge(0,2,0,8,30)]
    geo=r.triangle_geometry(S,H)
    assert geo=={'geometric_triangles_unordered':1,'geometric_triangles_oriented':6,'max_triangle_overlap':20}
    geo2=r.triangle_geometry(S,H+[copy.deepcopy(H[0])]);assert geo2['geometric_triangles_unordered']==2 and geo2['max_triangle_overlap']==20
    no=copy.deepcopy(H);no[2]['offset']+=1
    assert r.triangle_geometry(S,no)['geometric_triangles_unordered']==0
    far=copy.deepcopy(H);far[2]['start']=30;far[2]['end']=35
    assert r.triangle_geometry(S,far)['max_triangle_overlap']==0
    if ROOT.exists():shutil.rmtree(ROOT)
    original=ROOT/'original';empty=ROOT/'empty';original.mkdir(parents=True);empty.mkdir()
    arms=['K0']+[f'OR{i}' for i in range(5)]+[f'AP{i}' for i in range(5)]+['R8'];rows=[]
    for arm in arms:
        for null in (False,True):
            for lang in ('en','fi'):
                for t in range(4):
                    s,h=construct(24);rows.append(dict(id=arm+('_NULL' if null else ''),trial=429000000+t,control=null,language=lang,S=s,H=h))
    write_envelope(original/'export.json',rows)
    measured,summary,report=pipeline(original)
    # Producer projection is serialized and compared through the same comparator used below.
    producer=[{k:q[k] for k in ('id','trial','control','language','measurement')} for q in measured]
    write_envelope(original/'producer.json',producer);check_projection(measured,read_envelope(original/'producer.json'))
    for field in ('S2','triangle_agreements','closure_status','max_triangle_overlap','geometric_triangles_unordered'):
        bad=copy.deepcopy(producer)
        if field=='closure_status':bad[0]['measurement'][field]='UNKNOWN'
        else:bad[0]['measurement'][field]+=1
        write_envelope(original/'bad.json',bad);fail(lambda:check_projection(measured,read_envelope(original/'bad.json')))
    broken=copy.deepcopy(rows);broken[0]['H'][0]['arrows'][0][1]=999
    write_envelope(original/'bad_input.json',broken);fail(lambda:r.measure(read_envelope(original/'bad_input.json')[0]))
    broken=copy.deepcopy(rows);broken.pop();fail(lambda:r.validate(broken))
    broken=copy.deepcopy(rows);broken[0]=copy.deepcopy(broken[1]);fail(lambda:r.validate(broken))
    broken=copy.deepcopy(rows);broken[0]['language']='EN';fail(lambda:r.validate(broken))
    (original/'report.txt').write_text(report+'fault\n');(original/'report.sha256').write_text(hashtext(report+'fault\n'))
    fail(lambda:check_report(original,report));(original/'report.txt').write_text(report);(original/'report.sha256').write_text(hashtext(report))
    # Real support-floor crossing: five K0 physical triangles have 25 labels instead of 24.
    crossed=copy.deepcopy(rows)
    for q in crossed[:5]:q['S'],q['H']=construct(25)
    write_envelope(empty/'export.json',crossed);_,crossrows,crossreport=pipeline(empty)
    assert summary['K0']['floor_hits']['triangle_agreements']==0
    assert crossrows['K0']['floor_hits']['triangle_agreements']==5 and report!=crossreport
    # Real return shift: add a shared prefix and a return at lag 8 in one K0 record.
    shifted=copy.deepcopy(rows);shifted[0]['S']=[[0,1]+list(range(100,140)),[0,2]+list(range(200,240))];shifted[0]['S'][1][9]=shifted[0]['S'][0][9];shifted[0]['H']=[]
    write_envelope(empty/'export.json',shifted);_,_,shiftreport=pipeline(empty);assert report!=shiftreport
    # Re-export into empty owned directory and recreate measurements, comparison and exact prose.
    shutil.rmtree(empty);empty.mkdir();write_envelope(empty/'export.json',rows)
    rebuilt,rebuiltrows,rebuiltreport=pipeline(empty);check_projection(rebuilt,read_envelope(original/'producer.json'))
    assert encoded(measured)==encoded(rebuilt) and summary==rebuiltrows and report==rebuiltreport
    check_report(empty,report)
    return {'status':'PASS','records':len(rows),'rows':len(summary),'actual_support_floor':'0 to 5 of 8','physical_lag_shift':'lag 8','faults':['rehash H','rehash S2','rehash support','rehash closure status','rehash report','missing','duplicate','case'],'empty_directory_rebuild':True,'geometry':'shifted overlap, closure, repeated edge and repeated labels PASS'}
if __name__=='__main__':print(json.dumps(run(),indent=2))
