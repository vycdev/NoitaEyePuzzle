import itertools,json,math,time,hashlib,os
from collections import defaultdict
from independent473 import *
ROOT=os.path.dirname(__file__); G=ROOT+'/generated'; os.makedirs(G,exist_ok=True)
def ser(key): return [list(key[0]),[list(t) for t in key[1]]]
def run(n,words):
    reads=[0,2]; opts=[actions(n,r,reads) for r in reads]; fibres=defaultdict(set)
    base={'n':n,'reads':reads,'shuffle':list(range(1,n))+[0],'words':words,'cipher':[]}
    for deck in itertools.permutations(range(n)):
        for ts in itertools.product(*opts):
            key=(deck,ts); out=physical(base,key); fibres[tuple(itertools.chain.from_iterable(out))].add(key)
    out=[]; bodylens=[len(w) for w in words]; orbit_total=0; base_total=0
    for flat in itertools.product(range(n),repeat=sum(bodylens)):
        packet=dict(base); packet['cipher']=[]; k=0
        for l in bodylens: packet['cipher'].append(list(flat[k:k+l])); k+=l
        expected=fibres[flat]; u=unseen(packet); canon={(canonical(d,u),ts) for d,ts in expected}
        # Check all group elements and every time-step, including unused complete actions.
        for deck,ts in expected:
            original=physical(packet,(deck,ts),True)
            for perm in itertools.permutations(u):
                relabel=dict(zip(u,perm)); transformed=(tuple(relabel.get(c,c) for c in deck),ts)
                assert transformed in expected
                other=physical(packet,transformed,True)
                assert other[0]==original[0]
                assert other[1]==[[tuple(relabel.get(c,c) for c in step) for step in body] for body in original[1]]
        raw=Encoding(packet).solve(True); sym=Encoding(packet,True).solve(True)
        assert len(raw)==len(set(raw)) and set(raw)==expected
        assert len(sym)==len(set(sym)) and set(sym)==canon
        assert len(expected)==math.factorial(len(u))*len(canon)
        base_total+=len(raw); orbit_total+=len(sym)
        out.append({'cipher':packet['cipher'],'unseen':u,'physical':[ser(x) for x in sorted(expected)],'baseline':[ser(x) for x in sorted(raw)],'canonical':[ser(x) for x in sorted(canon)],'symmetry':[ser(x) for x in sorted(sym)]})
    path=f'{G}/finite_n{n}.json'
    with open(path,'w') as f: json.dump(out,f,separators=(',',':'),sort_keys=True)
    return {'n':n,'packets':len(out),'legal_keys':sum(map(len,fibres.values())),'nonempty':sum(bool(v) for v in fibres.values()),'empty':sum(not v for v in fibres.values()),'baseline':base_total,'canonical':orbit_total,'support_actions':[len(x) for x in opts],'sha256':hashlib.sha256(open(path,'rb').read()).hexdigest()}
start=time.monotonic(); records=[run(4,[[0,1],[1,0]]),run(5,[[0],[1]])]
with open(ROOT+'/FINITE_SEAL.json','w') as f: json.dump({'records':records,'elapsed':time.monotonic()-start,'time_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())},f,indent=2)
print(json.dumps(records))
