"""Integer corpus expectations and rational uniform-source transfer laws."""
from common511 import *
from fractions import Fraction as F
import collections, math, subprocess, sys
def rational(x):return dict(numerator=str(x.numerator),denominator=str(x.denominator),value=float(x))
def metrics(p):
    s=36*sum(p);early=sum(p[:4])/4;late=sum(p[4:8])/4;middle=sum(p[8:16])/8
    e=sum(p[:8])/sum(p) if sum(p) else None
    return dict(S2=rational(s),E8=rational(e) if e is not None else None,occupancy_1_4=rational(early),occupancy_5_8=rational(late),occupancy_9_16=rational(middle),rise_ratio=rational(late/early) if early else None,reachable=s>=40 and (e is not None and e<=F(3,10) or late>early),curve=[rational(q) for q in p])
def uniform(k,hist):
    A=k['A'];den=A*(A-1);ia=pow(k['alpha'],-1,83)
    increments=collections.Counter();reward=collections.Counter()
    for a in range(A):
        for b in range(A):
            if a!=b:
                increments[(k['beta'][b]-k['beta'][a])%83]+=1
                reward[(k['read'][a]-k['read'][b])%83]+=1
    dist=[0]*83;dist[0]=1;denpow=1;stop=[];diff=[]
    for ell in range(1,33):
        nxt=[0]*83
        for v,n in enumerate(dist):
            if n:
                for d,m in increments.items():nxt[(v+d)*ia%83]+=n*m
        dist=nxt;denpow*=den;assert sum(dist)==denpow
        stop.append(F(dist[0],denpow))
        diff.append(F(sum(n*reward[v] for v,n in enumerate(dist)),denpow*den))
    total=sum(hist);p=[];joined=F(0)
    for ell in range(1,33):
        joined+=F(hist[ell],total)*stop[ell-1]
        p.append(joined+F(sum(hist[ell+1:]),total)*diff[ell-1])
    return p
def census():
    clock('stage2_exact_census_before');print(priority(),flush=True)
    subprocess.run(['clang++','-O3','-std=c++17',str(D/'exact511.cpp'),'-o',str(GEN/'exact511')],check=True,env=env())
    books=json.loads((D/'BOOKS.json').read_text())
    for b in books:
        book=b['book'];dst=GEN/f'book{book}_exact.json'
        subprocess.run([str(GEN/'exact511'),str(GEN/'config.txt'),str(ROOT/b['encoded_pin']['path']),str(dst),str(GEN/f'book{book}_pairs.bin'),str(b['A'])],check=True,env=env(),timeout=max(1,clock('stage2_exact_book_'+str(book))-300))
        z=json.loads(dst.read_text());assert z['forks']==b['eligible_fork_pairs'] and z['histogram']==b['histogram']
    save('CENSUS_SEAL.json',dict(files=[pin(GEN/f"book{b['book']}_exact.json") for b in books],forks=sum(b['eligible_fork_pairs'] for b in books),cells_per_language=16,all_forks=True))
    clock('stage2_exact_census_checkpoint')
def summarize():
    clock('stage2_rational_summary_before');ks=json.loads((D/'CELLS.json').read_text())['cells'];books=json.loads((D/'BOOKS.json').read_text());per=[]
    for b in books:
        z=json.loads((GEN/f"book{b['book']}_exact.json").read_text())
        for row in z['cells']:
            k=next(k for k in ks if k['id']==row['id'] and k['A']==b['A'])
            q=dict(book=b['book'],language=b['language'],id=k['id'],A=b['A'],denominator=z['forks'],collision=F(row['collision_forks'],z['forks']),natural=[F(x,z['forks']) for x in row['natural_counts']],absorbed=[F(x,z['forks']) for x in row['absorbed_counts']],uniform=uniform(k,b['histogram']))
            per.append(q)
    rows=[]
    for id in sorted(set(k['id'] for k in ks)):
        rs=[q for q in per if q['id']==id];out=dict(id=id,group=next(k['group'] for k in ks if k['id']==id),collision_uniform={str(k['A']):rational(F(k['collision_uniform_unequal_numerator'],k['collision_uniform_unequal_denominator'])) for k in ks if k['id']==id})
        for law in ('natural','absorbed','uniform'):
            langs=[]
            for lang in ('en','fi'):
                bs=[q for q in rs if q['language']==lang];langs.append([sum(q[law][t] for q in bs)/len(bs) for t in range(32)])
            out[law]=metrics([(a+b)/2 for a,b in zip(*langs)])
        out['collision_natural']=rational(sum(sum(q['collision'] for q in rs if q['language']==lang)/sum(q['language']==lang for q in rs) for lang in ('en','fi'))/2)
        rows.append(out)
    maxima=[]
    for group in sorted(set(k['group'] for k in ks)):
        rs=[r for r in rows if r['group']==group];m=dict(group=group)
        for law in ('natural','absorbed','uniform'):
            s=max(rs,key=lambda r:F(int(r[law]['S2']['numerator']),int(r[law]['S2']['denominator'])))
            r=max(rs,key=lambda r:r[law]['rise_ratio']['value'] if r[law]['rise_ratio'] else -1)
            m[law]=dict(S2=s[law]['S2'],S2_cell=s['id'],rise_ratio=r[law]['rise_ratio'],rise_cell=r['id'])
        maxima.append(m)
    # Fixed ranking: reachability in exact natural AND absorbed laws; closest S2 to66,
    # then larger rising occupancy; at most two DISTINCT nonabelian groups.
    eligible=[r for r in rows if r['group']!='C83' and r['natural']['reachable'] and r['absorbed']['reachable']]
    eligible.sort(key=lambda r:(abs(r['natural']['S2']['value']-66),-r['natural']['rise_ratio']['value'],r['id']))
    chosen=[]
    for r in eligible:
        if r['group'] not in [x['group'] for x in chosen]:chosen.append(r)
        if len(chosen)==2:break
    save('EXACT_LAWS.json',dict(status='PASS_INTEGER_COUNTS_AND_RATIONAL_TRANSFER',source_weights='equal books within language, EN/FI each1/2;36 pairs per lag,1152 opportunities',cells=rows,menu_maxima=maxima,global_maxima='NOT_CERTIFIED; finite homogeneous-multiplier collision menu is a strict subclass of each affine family',selected=[r['id'] for r in chosen],selection_rule='reachable natural and absorbed; closest exact natural S2 to66, then largest natural rise; at most two distinct nonabelian groups'))
    clock('stage2_rational_summary_checkpoint')
    print(json.dumps(dict(selected=[r['id'] for r in chosen],maxima=maxima),indent=2),flush=True)
if __name__=='__main__':{'census':census,'summarize':summarize}[sys.argv[1]]()
