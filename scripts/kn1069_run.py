from kn1069_common import *
def geometry():
    return [[h['i'],h['start'],h['j'],h['other_start'],h['length']] for h in read(ROOT/'results/tied_faithful_1057_20261105/GEOMETRY1057.json')['passages']]
def constraints(ct,blocks):
    off=[sum(map(len,ct[:b])) for b in range(len(ct))];pairs=set()
    for i,j in itertools.combinations(range(len(ct)),2):
        pairs.update((off[i]+t,off[j]+t) for t in range(lcp(ct[i],ct[j])))
    for i,t,j,u,n in blocks:pairs.update((off[i]+t+k,off[j]+u+k) for k in range(n))
    return sorted(pairs)
def encode(p):
    z=[p.get('n',83),p['a'],len(p['ct']),p['cap'],p.get('limit',1),p.get('enumerate_unused',0),1,p['seed'],9 if p.get('trace') else 0]
    for v in p['w']:z.extend([1,v])
    z.extend(p.get('q',[-1]*p.get('n',83)))
    for c,r in zip(p['ct'],p['cr']):z.extend([len(c),len(r),*c,*r])
    pairs=p['equalities'];blocks=p['blocks'];z.extend([len(pairs),*sum([list(v) for v in pairs],[]),len(blocks),*sum([list(v) for v in blocks],[])])
    if p.get('trace'):z.extend(p['trace'])
    return ' '.join(map(str,z))+'\n'
def native(name,p,role,actions=None,model=None):
    assert clock('before_call',name=name,role=role)+p['cap']/60<185
    ip=G/f'inputs/{name}.in';pp=G/f'inputs/{name}.json';op=G/f'outputs/{name}.jsonl';ep=G/f'outputs/{name}.err'
    assert not op.exists() and not ip.exists(),('no repeated calls',name)
    write(pp,p);ip.write_text(encode(p));start=time.monotonic()
    args=[str(G/'engine'),str(actions or G/'tables/A27.actions'),str(model if model is not None else G/'tables/A27_order5.bin')]
    with ip.open() as fi,op.open('w') as fo,ep.open('w') as fe:
        z=subprocess.run(args,stdin=fi,stdout=fo,stderr=fe,timeout=p['cap']+20)
    rows=[json.loads(l) for l in op.read_text().splitlines()];assert z.returncode==0,(name,z.returncode,ep.read_text())
    assert rows[-1]['type']=='summary'
    row=dict(name=name,role=role,packet=pin(pp),input=pin(ip),output=pin(op),stderr=pin(ep),wall_seconds=time.monotonic()-start,summary=rows[-1],cap=p['cap'],actions=pin(actions or G/'tables/A27.actions'),model=pin(model or G/'tables/A27_order5.bin') if model!='-' else '-',binary=pin(G/'engine'))
    with (G/'CALLS1069.jsonl').open('a') as f:f.write(canon(row)+'\n')
    print(canon(dict(name=name,status=rows[-1]['status'],keys=rows[-1]['keys'],maximum_bound=rows[-1]['maximum_bound'],seconds=row['wall_seconds'])),flush=True)
    return row,rows
def verify(h,p):
    pt=decode_legal(h['keyword'],h['q'],p['ct'],p['cr'],p['a'],p.get('n',83))
    assert pt is not None and encrypt(h['keyword'],h['q'],pt,p['a'],p.get('n',83))==p['ct']
    flat=sum(pt,[]);assert all(flat[u]==flat[v] for u,v in p['equalities'])
    return pt
def wall_cases():
    return [c for c in read(ROOT/'results/anneal48_1063_20261105/DEVELOPMENT_INPUT_SEAL1063.json')['cases'] if c['kind']=='plant']
def packet(c,cap=300):
    p=read(c['packet']['path']);ans=read(c['answer']['path']);blocks=geometry()
    return dict(n=83,a=27,ct=p['ct'],cr=p['cr'],w=ans['w'],cap=cap,seed=1069200000+c['case'],blocks=blocks,equalities=constraints(p['ct'],blocks))
def table(n,a):
    buf=bytearray()
    for x,k in itertools.product(range(a),repeat=2):
        chart,H,moves=keyspace(n,a,x,k);invH={v:j for j,v in H.items()}
        for move in moves:
            inverse={v:j for j,v in enumerate(move)};buf.extend(invH[inverse[H[p]]] for p in range(n))
    p=G/f'tables/A{a}_N{n}.actions';p.write_bytes(buf);return p
