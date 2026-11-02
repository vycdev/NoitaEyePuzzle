"""Serial real-path control/cohort runner. Inputs never contain hidden answers."""
from common867 import *
import argparse, importlib.util, itertools, subprocess
from physical867 import encrypt,legal

def codec():
    p=ROOT/'results/arc_parity_20261101/rebuild788.py'
    spec=importlib.util.spec_from_file_location('frozen788',p)
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    return mod

def mapping(key):
    n=key['N'];out=[]
    for row in key['swaps']:
        t=list(range(n))
        for x,y in row:t[x],t[y]=t[y],t[x]
        out+=t
    return out

def null_draw(cipher,seed,forks):
    r=random.Random(seed);nodes=[dict(children={},fixed=False,label=None,parent=None)]
    paths=[]
    for b,body in enumerate(cipher):
        at=0;path=[]
        opening=max(f for i,j,f in forks if b in (i,j))
        for t,c in enumerate(body):
            if c not in nodes[at]['children']:
                nodes[at]['children'][c]=len(nodes)
                nodes.append(dict(children={},fixed=False,label=c,parent=at))
            at=nodes[at]['children'][c];path.append(at)
            if t<opening:nodes[at]['fixed']=True
        paths.append(path)
    # Fixed descendants imply fixed ancestors by construction.
    for node in nodes:
        children=list(node['children'].values())
        used={nodes[x]['label'] for x in children if nodes[x]['fixed']}
        if node['label'] is not None:used.add(node['label'])
        free=[x for x in children if not nodes[x]['fixed']]
        pool=[x for x in range(max(max(b) for b in cipher)+1) if x not in used]
        # The true N is passed through the face labels; generation guarantees
        # all N faces occur in these full-size packets. Checked by caller.
        for x,c in zip(free,r.sample(pool,len(free))):nodes[x]['label']=c
    out=[[nodes[x]['label'] for x in path] for path in paths]
    assert list(map(len,out))==list(map(len,cipher))
    assert all(x!=y for body in out for x,y in zip(body,body[1:]))
    for i,j,f in forks:
        assert out[i][:f]==cipher[i][:f]==out[j][:f]
        assert out[i][f]!=out[j][f]
    return out

def packet(name,trial,index,N,A,null=False):
    from source867 import draw,topology
    folder=G/'cohorts'/name;inp=folder/'inputs';ans=folder/'answers'
    inp.mkdir(parents=True,exist_ok=True);ans.mkdir(parents=True,exist_ok=True)
    s=draw(trial,index,A);key=build_key(867000000000+trial,N,A)
    old=codec();cipher=[old.encode(key,b) for b in s['pt']]
    assert all(old.decode(key,c)==p for c,p in zip(cipher,s['pt']))
    assert all(encrypt(key,b)==c for b,c in zip(s['pt'],cipher))
    assert all(x!=y for body in cipher for x,y in zip(body,body[1:]))
    assert len(set(sum(cipher,[])))==N
    if null:cipher=null_draw(cipher,trial+987654321,topology())
    ident=f'{name}_N{N}_{index}'
    p=dict(id=ident,N=N,A=A,D=key['D'],read=key['read'],cipher=cipher,
           null=null,source_language=s['language'],solver_seed=trial+1000000007)
    truth=dict(key=key,source=s,packet_hash=digest(p),null=null)
    write(inp/(ident+'.json'),p);write(ans/(ident+'.json'),truth)
    return inp/(ident+'.json'),ans/(ident+'.json')

def solve(p,output,cap,known=None):
    # This function gets public packet plus only the explicitly supplied actions.
    n=p['N'];a=p['A'];r=p['read'];X=sorted(r)[:min(14,a)]
    Y=[x for x in range(n) if x not in r][:min(13,n-a)]
    maps=[(-1 if x in X+Y else x) for j in range(a) for x in range(n)]
    if known:
        for letter,row in known.items():maps[letter*n:(letter+1)*n]=row
    inputpath=output.with_suffix('.txt')
    lines=[f'{n} {a} {len(p["cipher"])} {cap} {p["solver_seed"]}',
           ' '.join(map(str,r)),' '.join(map(str,p['D'])),' '.join(map(str,maps))]
    lines += [str(len(body))+' '+' '.join(map(str,body)) for body in p['cipher']]
    inputpath.write_text('\n'.join(lines)+'\n')
    tic=time.monotonic()
    child=subprocess.run([str(G/'solver867'),str(inputpath),str(output)],
                         capture_output=True,text=True,timeout=cap+20)
    if child.returncode:raise RuntimeError(('solver exit',child.returncode,child.stderr))
    z=read(output);z['launch_wall_s']=time.monotonic()-tic
    return z

def key_from_result(p,z):
    n=p['N'];rows=[]
    for a in range(p['A']):
        t=z['T'][a*n:(a+1)*n]
        row=[[x,t[x]] for x in range(n) if t[x]>x]
        X=sorted(p['read'])[:min(14,p['A'])]
        rows.append([pair for pair in row if pair[0] in X]+[pair for pair in row if pair[0] not in X])
    key=dict(N=n,A=p['A'],D=p['D'],read=p['read'],X=sorted(p['read'])[:min(14,p['A'])],
             Y=[x for x in range(n) if x not in p['read']][:min(13,n-p['A'])],swaps=rows)
    legal(key);return key

def grade(p,z,truth,variant=''):
    null=p['null'];key=truth['key'];pt=z['plaintext']
    row={k:v for k,v in z.items() if k not in ('T','plaintext')}
    row.update(id=p['id'],N=p['N'],A=p['A'],language=p['source_language'],null=null,
               input_hash=digest(p),output_hash=digest(z),full_characters=sum(map(len,p['cipher'])),
               complete=z['status']=='SAT',exact_reencryption=False,correct_characters=None,
               traced_characters=sum(map(len,pt)),traced_correct=None,actions_recovered=None)
    if not null:
        row['traced_correct']=sum(x==y for b,ref in zip(pt,truth['source']['pt']) for x,y in zip(b,ref))
    if z['status']=='SAT':
        recovered=key_from_result(p,z)
        row['exact_reencryption']=all(encrypt(recovered,b)==c for b,c in zip(pt,p['cipher']))
        assert row['exact_reencryption']
        row['actions_recovered']=sum(all(t==u for t,u in zip(z['T'][a*p['N']:(a+1)*p['N']],mapping(key)[a*p['N']:(a+1)*p['N']])) for a in range(p['A'])) if not null else None
        if not null:
            row['correct_characters']=row['traced_correct']
            truepairs=[{tuple(sorted(v)) for v in ps} for ps in key['swaps']]
            row['swaps_recovered']=sum(tuple(sorted(pair)) in truepairs[a] for a,ps in enumerate(recovered['swaps']) for pair in ps)
        write(G/'recovered'/(variant+p['id']+'.json'),dict(key=recovered,plaintext=pt))
        if variant:row['recovered_variant']=variant
    row['pass']=not null and row['correct_characters']==row['full_characters'] and row['exact_reencryption']
    return row

def cohort(name,base,indices,N=83,A=27,rung=1,cap=600,null=False,unknown=None):
    clock(name+'_before',N=N,A=A,rung=rung,cap_per_case=cap)
    paths=[packet(name,base+i,i,N,A,null) for i in indices]
    results=[];outs=[]
    for ip,ap in paths:
        p=read(ip);known={}
        # Only R0 and explicitly marked action-oracle diagnostics open actions.
        # Plaintext remains untouched until cohort outputs are sealed below.
        if rung==0 or unknown is not None:
            supplied=read(ap)['key'];m=mapping(supplied)
            keep=range(A) if rung==0 else range(unknown,A)
            known={a:m[a*N:(a+1)*N] for a in keep}
        op=G/'cohorts'/name/(p['id']+'.output.json')
        z=solve(p,op,cap,known)
        results.append((p,z,ap));outs.append(filepin(op))
        checkpoint(name+'_case_'+str(len(results)),status=z['status'],seconds=z['seconds'])
    seal=dict(name=name,outputs=outs,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_plaintext_grade=True)
    write(D/(name.upper()+'_SEAL.json'),seal)
    rows=[grade(p,z,read(ap)) for p,z,ap in results]
    write(D/(name.upper()+'.json'),dict(name=name,rung=rung,cap_s=cap,unknown_actions=unknown,rows=rows,
          passed=sum(x['pass'] for x in rows),count=len(rows),solver_pin=filepin(D/'solver867.cpp')))
    checkpoint(name+'_complete',rows=len(rows),passed=sum(x['pass'] for x in rows))
    return rows

def controls():
    clock('controls_before')
    old=codec();out=[]
    for j in range(12):
        n,a=(13,6) if j<6 else (83,27)
        key=build_key(867900000+j,n,a);r=random.Random(867910000+j)
        pt=[[r.randrange(a) for _ in range(40+j)],[r.randrange(a) for _ in range(51+j)]]
        c=[old.encode(key,b) for b in pt]
        assert [old.decode(key,b) for b in c]==pt
        assert [encrypt(key,b) for b in pt]==c
        p=dict(N=n,A=a,D=key['D'],read=key['read'],cipher=c,solver_seed=j)
        m=mapping(key);known={x:m[x*n:(x+1)*n] for x in range(a)}
        z=solve(p,G/f'control{j}.json',5,known)
        assert z['status']=='SAT' and z['plaintext']==pt and z['T']==m
        out.append(dict(id=j,N=n,A=a,status=z['status'],seconds=z['seconds'],characters=sum(map(len,pt))))
    # Six-card side => full matching; seven-card side => one fixed point.
    # Enumerate the one-unknown-action finite catalogue independently.
    def perfect(items):
        if not items:yield [];return
        x=items[0]
        for j in range(1,len(items)):
            for tail in perfect(items[1:j]+items[j+1:]):yield [[x,items[j]]]+tail
    def triples(pool):
        for sites in itertools.combinations(pool,6):yield from perfect(list(sites))
    tiny=[]
    for j in range(4):
        key=build_key(867920000+j,13,6);r=random.Random(j+1234)
        pt=[[r.randrange(6) for _ in range(36)] for _ in range(2)]
        c=[old.encode(key,b) for b in pt]
        if j%2:c[0][-1]=(c[0][-1]+1)%13
        m=mapping(key);p=dict(N=13,A=6,D=key['D'],read=key['read'],cipher=c,solver_seed=j)
        z=solve(p,G/f'tiny{j}.json',10,{x:m[x*13:(x+1)*13] for x in range(1,6)})
        witnesses=[]
        for x in triples(key['X']):
            for y in triples(key['Y']):
                k=dict(key,swaps=[x+y]+key['swaps'][1:]);valid=[]
                try:
                    # 788's decode reads swaps, not its redundant U table.
                    valid=[old.decode(k,b) for b in c]
                except ValueError:continue
                if [encrypt(k,b) for b in valid]==c:witnesses.append(mapping(k))
        assert (z['status']=='SAT')==bool(witnesses)
        if witnesses:assert z['T'] in witnesses
        else:assert z['status']=='UNSAT'
        tiny.append(dict(id=j,catalogue=1575,witnesses=len(witnesses),status=z['status'],seconds=z['seconds']))
    # Incorrect body reset / output corruption must travel the same solver path.
    key=build_key(867930000);pt=[0,1,2,3,4,5,6];c=old.encode(key,pt)
    p=dict(N=83,A=27,D=key['D'],read=key['read'],cipher=[c],solver_seed=1)
    p['cipher'][0][0]=next(x for x in key['D'] if key['D'].index(x) not in key['read'])
    m=mapping(key);z=solve(p,G/'corrupt.json',5,{a:m[a*83:(a+1)*83] for a in range(27)})
    assert z['status']=='UNSAT'
    write(D/'CONTROLS.json',dict(full_key=out,tiny_exhaustive=tiny,corrupt_fullkey=z['status'],passed=True))
    checkpoint('controls_complete',passed=True)

if __name__=='__main__':
    cmd=argparse.ArgumentParser();cmd.add_argument('stage');a=cmd.parse_args()
    if a.stage=='controls':controls()
    elif a.stage=='r0pilot':cohort('r0pilot',867100000,[0,1],rung=0,cap=5)
    elif a.stage=='r0fresh':cohort('r0fresh',867110000,[2,3,4,5],rung=0,cap=5);cohort('r0null',867120000,[0,1],rung=0,cap=5,null=True)
    elif a.stage=='r1pilot':cohort('r1pilot',867200000,[0,1])
    elif a.stage=='r1fresh':cohort('r1fresh',867210000,[2,3,4,5]);cohort('r1null',867220000,[0,1],null=True)
    elif a.stage=='r1null':cohort('r1null',867220000,[0,1],null=True)
    elif a.stage=='scale23':cohort('scale23',867230000,[0,1],N=23,A=11,cap=300)
    elif a.stage=='scale41':cohort('scale41',867240000,[0,1],N=41,A=20,cap=300)
    elif a.stage=='diagnostics':
        # Same R1 pilots, no source redrawing and no solver changes.
        for unknown in (0,1,2,4,8):
            name=f'oracle{unknown}';clock(name+'_before')
            src=G/'cohorts'/'r1pilot';results=[];outs=[]
            for index in (0,1):
                ident=f'r1pilot_N83_{index}';p=read(src/'inputs'/(ident+'.json'))
                truth=read(src/'answers'/(ident+'.json'));m=mapping(truth['key'])
                z=solve(p,G/f'{name}_{index}.json',120,{a:m[a*83:(a+1)*83] for a in range(unknown,27)})
                results.append((p,z,truth));outs.append(filepin(G/f'{name}_{index}.json'))
            write(D/(name.upper()+'_SEAL.json'),dict(outputs=outs,before_plaintext_grade=True))
            rows=[grade(*q,variant=name+'_') for q in results]
            write(D/(name.upper()+'.json'),dict(unknown_actions=unknown,supplied_action_bits=(27-unknown)*bits()['action_per_letter'],rows=rows))
            checkpoint(name+'_complete',passed=sum(r['pass'] for r in rows))
            if not all(r['pass'] for r in rows):break
    else:raise SystemExit('unknown stage')
