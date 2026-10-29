import hashlib, json, random, time, datetime
from pathlib import Path
import finite210 as f
R=f.R; G=R/'generated'; K=f.K
PINS={'MAPS.json':'e8ba8dbac7293e7adb1cb81c9c04c9e79966b3791e0d281429eddf9c83f132cc','PROTOCOL.json':'14f621e7622db4441c9ac8771db78ec50d9a977bc0368aa15a1952bfeffe5b6a','W1_E2_POWERS.json':'0788bfe30e9c7a466ee8c1f7799c081207db6e5a911414874820d48d10ad8e10'}
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def finish(z, mismatch=False, gate=True):
    if not gate:return 'STOP'
    if mismatch:return 'MISMATCH'
    return 'REFUTED' if z['general_reject'] else 'UNRESOLVED'
def random_case(r,positive):
    n=83; domains=[r.sample(range(n),s) for s in (20,21,22,20)]
    if positive: return f.plant(r.sample(range(n),n),r.sample(range(n),n),domains)
    return [dict(zip(d,r.sample(range(n),len(d)))) for d in domains]
def relabel(r,ms,n):
    a=r.sample(range(n),n); b=r.sample(range(n),n)
    return [{a[x]:b[y] for x,y in m.items()} for m in ms]
def fixture():
    obj=json.loads((R/'STRICT_WITNESS.json').read_text()); return obj['n'],[{int(x):y for x,y in m.items()} for m in obj['maps']]
def batch(seed,count, include_random):
    r=random.Random(seed); n,original=fixture(); result=[]; start=time.monotonic()
    kinds=[('positive',83),('constructed',n)] + ([('injection',83)] if include_random else [])
    for kind,size in kinds:
        for index in range(count):
            ms=relabel(r,original,n) if kind=='constructed' else random_case(r,kind=='positive')
            z=f.checked(ms,size)
            result.append({'kind':kind,'case':index,'maps':ms,'result':z})
    seconds=time.monotonic()-start
    totals={kind:{'cases':count,'rejected':sum(x['result']['general_reject'] for x in result if x['kind']==kind)} for kind,_ in kinds}
    return result,totals,seconds
def save_bulk(name,obj):
    p=G/name; p.write_text(json.dumps(obj,separators=(',',':'))); return {'path':str(p.relative_to(R)), 'bytes':p.stat().st_size,'sha256':digest(p)}
def target_reader():
    base=Path('/Users/vycdev/code/NoitaEyePuzzle-lane14/results/passage_map_group_structure_20261029')
    for name,pin in PINS.items(): assert digest(base/name)==pin
    objs=[]
    with (base/'MAPS.json').open() as file:
        depth=0; buf=[]; quoted=False; escape=False; index=-1
        while len(objs)<4:
            c=file.read(1); assert c
            if depth==0:
                if c=='{': depth=1; index+=1; buf=['{'] if index else []
                continue
            if index: buf.append(c)
            if quoted:
                if escape: escape=False
                elif c=='\\': escape=True
                elif c=='"': quoted=False
            elif c=='"': quoted=True
            elif c=='{': depth+=1
            elif c=='}':
                depth-=1
                if not depth and index: objs.append(json.loads(''.join(buf)))
    assert [o['id'] for o in objs]==[1,2,3,4]
    objs.sort(key=lambda o:o['offset']); assert [o['offset'] for o in objs]==[-25,5,10,40] and all(o['i']==1 and o['j']==2 for o in objs)
    ms=[dict(o['arrows']) for o in objs]; assert tuple(map(len,ms))==(20,21,22,20) and all(len(set(m.values()))==len(m) for m in ms)
    return ms
if __name__=='__main__':
    import sys
    mode=sys.argv[1]
    if mode=='freeze':
        cap=json.loads((R/'CAPABILITY.json').read_text()); assert cap['strict_improvement'] and not cap['full_n3']['false_rejections']
        n,ms=fixture(); reject=f.checked(ms,n); good=f.checked(f.plant(list(range(3)),list(range(3)),[range(3)]*4),3)
        assert finish(reject)=='REFUTED' and finish(good)=='UNRESOLVED' and finish(good,mismatch=True)=='MISMATCH' and finish(good,gate=False)=='STOP'
        f.save('REHEARSAL.json',{'branches':['REFUTED','UNRESOLVED','MISMATCH','STOP'],'exporter':'f.save; graph and independent checker','passed':True})
        f.save('PROTOCOL.json',{'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'namespace':210000000,'pilot_seed':210000000,'main_seed':210000100,'sampling':'Python Random; independent random domains, uniform h,g or independent injections; constructed uses independent site and output relabelings of single witness','pilot':'32 positives and 32 transformed witness; require 0 false rejects, >=24 witness rejects, complete checker agreement and projected runtime plus 20 minute reserve','main':'128 each positive, independent injection N83, transformed witness at validated N','source_sha256':{p.name:digest(p) for p in (R/'finite210.py',R/'run210.py',R/'baseline210.py',R/'STRICT_WITNESS.json')},'target_pins':PINS,'success':'per-component all d eliminated refutes general; d=83 eliminated refutes single cycle; surviving d unresolved; no orbit-size summation','one_target_read':True})
    elif mode=='pilot':
        p=json.loads((R/'PROTOCOL.json').read_text()); assert all(digest(R/k)==v for k,v in p['source_sha256'].items()); rows,totals,sec=batch(p['pilot_seed'],32,False)
        elapsed=(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime(2026,10,29,17,11,36,tzinfo=datetime.timezone.utc)).total_seconds()
        passed=totals['positive']['rejected']==0 and totals['constructed']['rejected']>=24 and elapsed+sec*6+1200<10800
        f.save('PILOT.json',{'totals':totals,'seconds':sec,'projected_main_seconds':sec*6,'agreement':'all cases','pass':passed,'bulk':save_bulk('pilot.json',rows)})
    elif mode=='main':
        assert json.loads((R/'PILOT.json').read_text())['pass']; p=json.loads((R/'PROTOCOL.json').read_text()); assert all(digest(R/k)==v for k,v in p['source_sha256'].items())
        rows,totals,sec=batch(p['main_seed'],128,True); valid=totals['positive']['rejected']==0
        f.save('MAIN.json',{'totals':totals,'seconds':sec,'agreement':'all cases','valid':valid,'bulk':save_bulk('main.json',rows)})
    elif mode=='seal':
        assert json.loads((R/'PILOT.json').read_text())['pass'] and json.loads((R/'MAIN.json').read_text())['valid']
        p=json.loads((R/'PROTOCOL.json').read_text()); assert all(digest(R/k)==v for k,v in p['source_sha256'].items())
        names=['finite210.py','baseline210.py','run210.py','STRICT_WITNESS.json','PROTOCOL.json','CAPABILITY.json','REHEARSAL.json','PILOT.json','MAIN.json']
        f.save('SEAL.json',{'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'sha256':{name:digest(R/name) for name in names},'bulk':{name:digest(G/name) for name in ('pilot.json','main.json')}})
    elif mode=='target':
        seal=json.loads((R/'SEAL.json').read_text()); assert all(digest(R/k)==v for k,v in seal['sha256'].items()) and all(digest(G/k)==v for k,v in seal['bulk'].items()); assert not (R/'TARGET.json').exists()
        ms=target_reader(); z=f.checked(ms,83)
        f.save('TARGET.json',{'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'records':[1,2,3,4],'pins':PINS,'general':finish(z),'single_83_cycle':'REFUTED' if z['cycle_reject'] else 'UNRESOLVED','certificate':z,'agreement':'independent modular closure and witness walk passed'})
