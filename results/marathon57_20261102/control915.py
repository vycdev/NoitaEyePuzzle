from runtime915 import *
from source901 import build,null,normalize
from observe901 import source,observe,windows,pack,Hit,NAT
from cmap915 import encrypted_map
from keys901 import key,encode
import random,copy
EVENTS=['CMAP','LATE5','C','no_double']
def discover(ct):
    a,_=pack(ct);hs=(Hit*2000)();n=NAT.discover(a,hs,2000);assert n>=0
    return [(h.i,h.j,h.s,h.t,h.d,h.rich,h.literal)for h in hs[:n]]
def transport(pt,hs):
    ws=windows(pt)
    k=sum(any(a==i and b==j and d==u-s and lo<=s and s+n<=hi for a,b,lo,hi,d,rich,lit in hs)for i,j,s,u,n in ws)
    return dict(source_passages=len(ws),transported=k)
def row(pt,ct,pid):
    r=observe(ct);m=encrypted_map(ct);r.update(CMAP=bool(m.pop('MAPW')),ciphertext_map=m)
    r.update(transport(pt,discover(ct)));r['no_double']=r['doubles']==0;r['C']=bool(r['CMAP']and r['LATE5']and r['no_double'])
    freq=collections.Counter(v for x in ct for v in x);N=sum(freq.values());probs=[freq[i]/N for i in range(83)]
    r['flatness']=dict(labels=len(freq),entropy=-sum(p*math.log2(p)for p in probs if p),chi2=sum((freq[i]-N/83)**2/(N/83)for i in range(83)),IC=sum(v*(v-1)for v in freq.values())/(N*(N-1)),maximum=max(freq.values()),minimum=min(freq[i]for i in range(83)))
    r.update(packet_id=pid,map_packet_id=pid,late_packet_id=pid)
    return r
def integrity(p):
    r=p['row'];e=[]
    if r['packet_id']!=r['map_packet_id']or r['packet_id']!=r['late_packet_id']:e.append('CROSS_PACKET')
    if r['C']!=bool(r['CMAP']and r['LATE5']and r['no_double']):e.append('WRONG_C')
    if r['no_double']!=(r['doubles']==0):e.append('WRONG_NO_DOUBLE')
    return e
def summarize(rs):
    n=len(rs);ev={e:sum(bool(r[e])for r in rs)for e in EVENTS};den=sum(r['source_passages']for r in rs);num=sum(r['transported']for r in rs)
    return dict(n=n,events=ev,rates={e:k/n for e,k in ev.items()},interval95={e:interval(k,n)for e,k in ev.items()},source_passages=den,transported=num,TE=num/den if den else None,flatness={k:dict(mean=statistics.mean(r['flatness'][k]for r in rs),median=statistics.median(r['flatness'][k]for r in rs))for k in rs[0]['flatness']})
def final_label(rs,ns,errors=()):
    if errors:return 'FAILED_CONTROL'
    ref=interval(23,1024);k=sum(r['CMAP']for r in rs);nk=sum(r['CMAP']for r in ns)
    return 'PASS'if len(rs)==len(ns)==1024 and ref[0]<=k/1024<=ref[1]and nk<=2 else 'FAILED_CONTROL'
def precheck():
    clock('STAGE0_PRECHECK_BEFORE');t=time.monotonic();pins=json.loads((P/'PINS.json').read_text());checks=[]
    for x in pins['copies']:
        checks.append(dict(path=x['copy'],ok=sha(ROOT/x['copy'])==x['sha256']))
    assert all(c['ok']for c in checks)
    for i in range(64):
        r=random.Random(seed(f'915|precheck|pt|{i}'));pt=[[r.randrange(27)for _ in range(n)]for n in L];ct,g=encode(pt,key(f'915|precheck|key|{i}',27,'I_ARC'));assert list(map(len,ct))==L and g==[0,0]
    save('PRECHECK.json',dict(status='PASS',hash_checks=checks,roundtrips=64,inverse_bodies=576,seconds=charge('precheck',t)));clock('STAGE0_PRECHECK_CHECKPOINT')
def control():
    clock('STAGE0_CONTROL_BEFORE');t=time.monotonic();assert (datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()<1500
    path=ROOT/'data/reference_texts/newton_ms28_english_tablet.txt';assert sha(path)=='c9b5713cf76b1ecd3dd5954802d7976578248094b8a50aab2de08d9e8a88bc19'
    book=dict(label='Newton',lang='en',words=normalize(path.read_text(),'en').split(),A=27);rs=[];ns=[];rejections=collections.Counter();attempts=0;fixture=None
    with(G/'control/packets.jsonl').open('w')as pf,(G/'control/rows.jsonl').open('w')as rf:
        for i in range(1024):
            s=build(book,'HDR_I',f'915|control|source|{i}');q,nr=null(s,book,f'915|control|null|{i}');k=key(f'915|control|key|{i}',27,'I_ARC');rejections.update(s['rejections']);attempts+=nr['attempts'];assert windows(s['pt'])==windows(q)
            for isn,pt in [(False,s['pt']),(True,q)]:
                ct,g=encode(pt,k);assert g==[0,0];pid=f'915|control|I_ARC|{i}|{isn}';r=row(pt,ct,pid);r.update(index=i,is_null=isn,machine='I_ARC',book='Newton');p=dict(pt=pt,ct=ct,key=k,row=r)
                if not isn:p.update(source=s,null_pt=q,null_receipt=nr)
                assert not integrity(p);(ns if isn else rs).append(r);pf.write(canonical(p)+'\n');rf.write(canonical(r)+'\n')
                if fixture is None:fixture=p
            if i%128==127:clock('STAGE0_PROGRESS',packets=i+1)
    faults={}
    for name in ['cross_packet','wrong_C']:
        p=copy.deepcopy(fixture)
        if name=='cross_packet':p['row']['late_packet_id']='another'
        else:p['row']['C']=not p['row']['C']
        e=integrity(p);assert e;faults[name]=dict(errors=e,final_label=final_label(rs,ns,e));assert faults[name]['final_label']=='FAILED_CONTROL'
    out=dict(status=final_label(rs,ns),parent=summarize(rs),null=summarize(ns),reference911=dict(CMAP=23,n=1024,exact95=interval(23,1024)),paired={e:paired([r[e]for r in rs],[r[e]for r in ns])for e in EVENTS},faults=faults,rejections=dict(rejections),null_attempts=attempts,inverse_bodies=18432,seconds=charge('control',t))
    save('CONTROLS.json',out);clock('STAGE0_CHECKPOINT',status=out['status'],events=out['parent']['events']);return out
if __name__=='__main__':
    precheck();control()
