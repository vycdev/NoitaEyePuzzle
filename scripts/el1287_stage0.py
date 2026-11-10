from el1287_common import *
def brute(ct,n,minside=2,maxgap=4,minagree=0):
    out=[];cut=[0]*len(ct)
    for i in range(len(ct)):
        for j in range(i+1,len(ct)):cut[j]=max(cut[j],lcp(ct[i],ct[j]))
    for i in range(len(ct)):
      for j in range(i+1,len(ct)):
       for delta in range(1-len(ct[i]),len(ct[j])):
        begin=max(cut[i],cut[j]-delta);end=min(len(ct[i]),len(ct[j])-delta)
        for s in range(begin,end):
         for e in range(s+minside,end):
          f=amap(ct[i][s:e],ct[j][s+delta:e+delta])
          if f is None:continue
          for gap in range(1,maxgap+1):
           for u in range(e+gap+minside,end+1):
            g=amap(ct[i][e+gap:u],ct[j][e+gap+delta:u+delta])
            if g is None:continue
            common=set(f)&set(g);agree=sum(f[x]==g[x] for x in common)
            if agree<minagree:continue
            out.append((i,j,s,e,s+delta,u+delta,gap,len(f),len(g),len(set(g)-set(f)),len(common),agree,drift(f,g)[0],e-s-len(f),u-e-gap-len(g)))
    return sorted(out)
def run():
    clock('stage0_before')
    proto=read(ROOT/'results/eyegeom_1279_20261110/PROTOCOL.json')
    for p in proto['code_pins']:assert pin(ROOT/p['path'])==p
    assert pin(ROOT/proto['geometry']['path'])==proto['geometry']
    paths=[ROOT/'results/eyegeom_1279_20261110'/p for p in ('RECIPE.md','PROTOCOL.json','EYE_GEOMETRY.json','DEV_MANIFEST.json')]+[ROOT/'results/editcells_1267_20261110/REPAIRED_CONTRACT.json',ROOT/'notes/EDITDRIFT_20261111.md']
    paths += [ROOT/'scripts'/p for p in ('eg1279_common.py','eg1279_priors.py','eg1279_generator.py','eg1279_detect.cpp','ed1286_common.py')]
    dump('PINS',dict(start_utc=START.isoformat(),inputs=[pin(p) for p in paths],max_workers=1,max_processes=2,eye_not_opened=True))
    for src,dest in [('eg1279_detect.cpp','detect.dylib'),('el1287_detect.cpp','link.dylib')]:
        subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts'/src),'-o',str(G/dest)],check=True,timeout=90)
    dev=[]
    for case in (1,3):
        z=read(ROOT/f'results/eyegeom_1279_20261110/dev/case{case}.json')
        actual=discover(z['ciphertext']);assert actual==z['detected_windows']
        dev.append(dict(case=case,windows=len(actual),found=len(recall(actual,False)),parents=18,identical=True))
    # An independent finite completion oracle, checking the support formula.
    rng=random.Random(1287000000000);perms=list(itertools.permutations(range(4)));completion_checks=[]
    for rep in range(100):
        p=rng.choice(perms);q=rng.choice(perms);f={x:p[x] for x in range(4) if rng.randrange(2)};g={x:q[x] for x in range(4) if rng.randrange(2)}
        exact=min(sum(a!=b for a,b in zip(u,v)) for u in perms if all(u[x]==y for x,y in f.items()) for v in perms if all(v[x]==y for x,y in g.items()))
        assert drift(f,g)[0]==exact,(f,g,drift(f,g),exact)
        completion_checks.append(exact)
    tiny=[]
    for rep in range(24):
        n=11+rep%3;r=random.Random(1287001000000+rep);ct=[]
        for _ in range(3):
            row=[r.randrange(n)]
            for k in range(13):row.append(r.choice([x for x in range(n) if x!=row[-1]]))
            ct.append(row)
        got=sorted(tuple(z[k] for k in FIELDS) for z in candidates(ct,2,4,0,n));want=brute(ct,n)
        assert got==want,rep
        tiny.append(dict(seed=1287001000000+rep,deck=n,candidates=len(got),passed=True))
    # Structural linkability of ALL true one/two-position edit splits in ten
    # supplied-key packets, before tuning length/evidence thresholds.
    corpus=corpora(ROOT/'results/eyegeom_1279_20261110/SOURCES.json');checks=[]
    for rep in range(10):
        solver,answer=packet('L1249','en' if rep<5 else 'fi','T',1287002000000+rep,corpus,rep%2)
        ct,states=encode(answer['plaintext'],answer['reset_deck'],answer['moves'],True)
        br=geometry()['S3'];runs=intervals(br['windows'],[],br['edit_cells'])
        count=0
        for a,b in itertools.combinations(runs,2):
            if (a['i'],a['j'],a['t']-a['s'])!=(b['i'],b['j'],b['t']-b['s']):continue
            a,b=sorted((a,b),key=lambda w:w['s']);end=a['s']+a['n'];gap=b['s']-end
            if not 1<=gap<=2:continue
            f=arrows(ct,a);g=arrows(ct,b)
            x=a['i'];y=a['j'];f0=compose(states[y][a['t']],inverse(states[x][a['s']]));f1=compose(states[y][b['t']],inverse(states[x][b['s']]))
            true_d=sum(u!=v for u,v in zip(f0,f1));assert all(f0[x]==v for x,v in f.items()) and all(f1[x]==v for x,v in g.items())
            assert drift(f,g)[0]<=true_d
            delta=a['t']-a['s'];stop=b['s']+b['n']
            pair=[ct[a['i']][a['s']:stop],ct[a['j']][a['t']:stop+delta]]
            enum=candidates(pair,min(a['n'],b['n']),2,0,N,False)
            witnesses=[z for z in enum if (z['s'],z['e'],z['t'],z['u'],z['gap'])==(0,a['n'],0,stop-a['s'],gap)]
            assert len(witnesses)==1 and witnesses[0]['drift']<=true_d
            count+=1
        checks.append(dict(seed=answer['seed'],language=answer['language'],true_edit_split_pairs=count,all_linkable_at_true_d=True))
    dump('STAGE0',dict(dev_replay=dev,completion_checks=len(completion_checks),tiny_packets=tiny,tiny_candidates=sum(x['candidates'] for x in tiny),known_key_plants=checks,true_split_pairs=sum(x['true_edit_split_pairs'] for x in checks),structural_not_tuned_acceptance=True))
    clock('stage0_checkpoint',dev=dev,tiny_packets=len(tiny),true_pairs=sum(x['true_edit_split_pairs'] for x in checks))
if __name__=='__main__':run()
