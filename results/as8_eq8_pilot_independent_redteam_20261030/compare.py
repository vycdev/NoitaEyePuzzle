"""Frozen field comparator. Opens only manifest-authenticated pilot streams after seal."""
import hashlib,json,pathlib,sys
ARMS=('K0','LF4','AS8','EQ8');TRIALS=(386100000,386100003,386100001,386100004,386100002,386100005,386100009,386100006)
def read_stream(path):return [json.loads(x) for x in path.read_text().splitlines() if x.strip()]
def find(obj,names):
    if isinstance(obj,dict):
        for n in names:
            if n in obj:return obj[n]
        for value in obj.values():
            if isinstance(value,dict):
                q=find(value,names)
                if q is not None:return q
    return None
def identify(r):
    a=find(r,('id','arm','law'));t=find(r,('trial','seed'));kind=find(r,('kind',))
    if isinstance(a,str):
        if a.endswith('_NULL'):a=a[:-5];kind='null'
        elif kind not in ('null','original'):kind='null' if find(r,('null_receipt',)) is not None else 'original'
    return t,a,kind
def index(rows):
    result={}
    for r in rows:
        k=identify(r)
        if k[0] in TRIALS and k[1] in ARMS:
            if k in result:raise ValueError('duplicate producer row '+str(k))
            result[k]=r
    return result
def cmp(own,ownscore,packets,scores):
    P=index(packets);Q=index(scores);out=[]
    for r in own:
        key=(r['trial'],r['id'],r['kind']);p=P.get(key,{});q=Q.get(key,{});s=ownscore[key]
        pk=find(p,('key',)) or {};base=('deck','read','actions','S','regionF','regionN','core_pairs','core_attempts')
        cases={'source':(r['pt'],find(p,('pt',))),'base_core':({k:r['key'].get(k) for k in base},{k:pk.get(k) for k in base}),'ciphertext':(r['S'],find(p,('S',))),'null_receipt':(r['receipt'],find(p,('null_receipt',))) if r['kind']=='null' else (None,None),
          'lag_counts':(s['lag_counts'],find(q,('lag_counts','hits'))),'opportunities':(s['opportunities'],find(q,('opportunities',))),'S2':(s['S2'],find(q,('S2',))),'E8':(s['E8'],find(q,('E8',))),'support':(s['support']['best'],find(q,('triangle_agreements','best'))),'conflicts':(bool(s['support']['conflicts']),bool(find(q,('triangle_failures','bad','conflicts')))),'flags':(s['floors'],find(q,('hits','floors')))}
        fields={k:{'match':a==b,'producer_present':p!={} and (b is not None or k=='null_receipt' and r['kind']=='original')} for k,(a,b) in cases.items()}
        out.append({'key':key,'packet_present':bool(p),'score_present':bool(q),'fields':fields})
    return out
def authenticate(root,manifest,name):
    x=next(x for x in manifest['files'] if x['path'].endswith('/generated/'+name));p=root/'generated'/name;b=p.read_bytes();assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256'];return p
if __name__=='__main__':
    ownpath,scorepath,producerroot,manifestpath,out=sys.argv[1:];root=pathlib.Path(producerroot);manifest=json.loads(pathlib.Path(manifestpath).read_text());P=read_stream(authenticate(root,manifest,'pilot_packets.jsonl'));Q=read_stream(authenticate(root,manifest,'pilot_scores.jsonl'));own=json.loads(pathlib.Path(ownpath).read_text());rows=json.loads(pathlib.Path(scorepath).read_text())['scores'];idx={(x['trial'],x['id'],x['kind']):x for x in rows};result=cmp(own,idx,P,Q);pathlib.Path(out).write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
