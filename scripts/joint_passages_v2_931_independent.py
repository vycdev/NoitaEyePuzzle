"""Independent931 physical, geometry, source, supplies and forecast recount.

Imports no production encoder, grader, geometry or forecast function.
"""
import os,sys,json,math,hashlib,datetime,time,random
from pathlib import Path
for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS']:os.environ[k]='1'
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1];D=ROOT/'results/joint_passages_v2_20261102';G=D/'generated';ABC='abcdefghijklmnopqrstuvwxyz '
def rd(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def geom(p):
    assert list(map(len,p['cipher']))==[98,102,117,101,136,123,118,119,113]
    rel=[];op=[]
    for h in p['passages']:
        x=p['cipher'][h['i']][h['start']:h['end']];y=p['cipher'][h['j']][h['other_start']:h['other_end']]
        rel.append([[i for i,v in enumerate(x) if v==u] for u in x]==[[i for i,v in enumerate(y) if v==u] for u in y])
    for i,j,f in p['tree']:
        x,y=p['cipher'][i],p['cipher'][j];op.append(x[:f]==y[:f] and x[f]!=y[f])
    assert len(rel)==18 and all(rel) and len(op)==36 and all(op)
    return dict(passages=sum(rel),openings=sum(op),no_doubles=all(x!=y for row in p['cipher'] for x,y in zip(row,row[1:])))
def legal(k):
    r=k['read'];n=83;a=27
    assert k['N']==n and k['A']==a and len(set(r))==a
    assert all(0<=v<n and (v+1)%n not in r for v in r)
    assert sum((r[(i+1)%a]-r[i])%n for i in range(a))==n and sorted(k['D'])==list(range(n))
    X=set(sorted(r)[:14]);Y=set(sorted(set(range(n))-set(r))[:13]);assert len(k['swaps'])==a
    for row in k['swaps']:
        assert len(row)==6 and len(set(sum(row,[])))==12
        assert all(x!=y and x in X and y in X for x,y in row[:3])
        assert all(x!=y and x in Y and y in Y for x,y in row[3:])
def enc(k,pt):
    legal(k);n=83;out=[]
    for body in pt:
        pos=[k['D'].index(face) for face in range(n)];cipher=[]
        for t,v in enumerate(body):
            assert 0<=v<27
            site=k['read'][(v+sum(body[max(0,t-3):t])+min(t,3))%27];cipher.append(pos.index(site))
            perm={i:i for i in range(n)}
            if t>=3:
                for x,y in k['swaps'][body[t-3]]:perm[x]=y;perm[y]=x
            pos=[perm[(q+n-1)%n] for q in pos]
        out.append(cipher)
    return out

def groups(p,context=0):
    lens=list(map(len,p['cipher']));off=[sum(lens[:i]) for i in range(9)];parent=list(range(sum(lens)))
    def root(q):
        while parent[q]!=q:q=parent[q]
        return q
    def join(x,y):
        x,y=root(x),root(y)
        if x!=y:parent[max(x,y)]=min(x,y)
    for i,j,f in p['tree']:
        for t in range(f):join(off[i]+t,off[j]+t)
    for h in p['passages']:
        for t in range(-context,h['length']):join(off[h['i']]+h['start']+t,off[h['j']]+h['other_start']+t)
    gs={}
    for q in range(sum(lens)):gs.setdefault(root(q),[]).append(q)
    return list(gs.values())
def bankdp(fixed):
    known={int(k):v for k,v in fixed.items()};answer=0
    for origin in ([known[0]] if 0 in known else range(83)):
        rel={i:(v-origin)%83 for i,v in known.items()}
        if rel.get(0,0)!=0:continue
        dist={0:1}
        for i in range(1,27):
            new={};running=0
            for v in range(2*i,83-2*(27-i)+1):
                running=sum(w for p,w in dist.items() if p<=v-2)
                if i not in rel or rel[i]==v:new[v]=running
            dist=new
        answer+=sum(dist.values())
    return answer

def supplied_check(p,z=None):
    f=p['fixed'];counts=[len(f[k]) for k in ['D_partial','read_partial','actions_partial']]
    bc=bankdp(f['read_partial']);action=math.log2(math.factorial(14)//math.factorial(8)//48 * (math.factorial(13)//math.factorial(7)//48))
    parts=[math.log2(math.factorial(83-counts[0])),math.log2(bc),(27-counts[2])*action]
    if z is not None and z['status']=='SAT':
        k=z['key'];legal(k)
        for q,v in f['D_partial'].items():assert k['D'][int(q)]==v
        for q,v in f['read_partial'].items():assert k['read'][int(q)]==v
        for q,row in f['actions_partial'].items():
            m=list(range(83))
            for x,y in k['swaps'][int(q)]:m[x],m[y]=m[y],m[x]
            assert m==row
    return sum(parts)

def run():
    tic=time.monotonic();sat=[];packets=[]
    for ident in ['prepilot','control','plant0','plant1','null']:
        p=rd(G/'inputs'/f'{ident}.json');t=rd(G/'answers'/f'{ident}.json');g=geom(p)
        assert enc(t['key'],t['source']['pt'])==p['cipher']
        norm=(G/'books'/f'text{t["source"]["book"]}.txt').read_text();texts=['']*9
        for w in t['source']['windows']:
            fragment=norm[w['offset']:w['offset']+w['length']];assert len(texts[w['body']])==w['target_start'];texts[w['body']]+=fragment
        base=[[ABC.index(x) for x in s] for s in texts];assert base==t['source']['base']
        flat=sum(base,[]);projected=flat[:]
        for group in groups(p,3):
            for q in group:projected[q]=flat[min(group)]
        assert projected==sum(t['source']['pt'],[])
        assert hashlib.sha256(canon(groups(p)).encode()).hexdigest()==p['class_digest']
        packets.append(dict(id=ident,source_windows_verified=True,**g))
    lad=rd(D/'LADDER.json');allrows=lad['rows'];ab=rd(D/'ABLATIONS.json') if (D/'ABLATIONS.json').exists() else dict(rows=[])
    outputs=[(r['output'],r) for r in allrows]+[(r['output'],None) for r in ab['rows']]
    outputs += [(r['output'],None) for r in rd(D/'ENGINE.json')['rows']]
    outputs += [(rd(D/'CONTROLS.json')['full_supply']['output'],None)]
    for pin,r in outputs:
        assert sha(pin['path'])==pin['sha256'];z=rd(pin['path']);p=rd(z['input']['path']);assert sha(z['input']['path'])==z['input']['sha256']
        bits=supplied_check(p,z)
        if r is not None:assert abs(bits-r['unknown_bits'])<1e-8 and z['seconds']==r['seconds'] and z['status']==r['status']
        if z['status']=='SAT':
            assert enc(z['key'],z['plaintext'])==p['cipher'];flat=sum(z['plaintext'],[])
            assert all(len({flat[q] for q in g})==1 for g in groups(p))
            for i,j,f in p['tree']:assert z['plaintext'][i][:f]==z['plaintext'][j][:f] and z['plaintext'][i][f]!=z['plaintext'][j][f]
            ident=p['id'];t=rd(G/'answers'/f'{ident}.json');diffs=[[b,j,x,y] for b,(u,v) in enumerate(zip(t['source']['pt'],z['plaintext'])) for j,(x,y) in enumerate(zip(u,v)) if x!=y]
            if r is not None and r['case']!='null':assert diffs==r['grade']['differences'] and 1027-len(diffs)==r['grade']['correct']
            sat.append(dict(output=pin['path'],characters=1027,correct=1027-len(diffs),reencryption=True,equivalence=True))
    fr=rd(D/'FORECAST.json');solved={c:[r for r in allrows if r['case']==c and r['status']=='SAT'] for c in ['plant0','plant1']}
    independent_label='FAILED_CONTROL' if lad['failed_control'] else 'JOINT_WALL';fit=None
    if min(map(len,solved.values()))>=2:
        def regression(rr):
            xs=[r['unknown_bits'] for r in rr];ys=[math.log(max(.001,r['seconds'])) for r in rr];xm=sum(xs)/len(xs);ym=sum(ys)/len(ys)
            b=sum((x-xm)*(y-ym) for x,y in zip(xs,ys))/sum((x-xm)**2 for x in xs);return b,ym-b*xm
        allsol=sum(solved.values(),[]);b,a=regression(allsol);slopes=[0.]
        for rr in solved.values():
            slopes.append(regression(rr)[0])
            for i,r in enumerate(rr):
                for s in rr[:i]:slopes.append((math.log(max(.001,r['seconds']))-math.log(max(.001,s['seconds'])))/(r['unknown_bits']-s['unknown_bits']))
        steep=max(slopes);inter=max(math.log(max(.001,r['seconds']))-steep*r['unknown_bits'] for r in allsol)
        total=math.log2(math.factorial(83))+math.log2(83*math.comb(55,26))+27*math.log2(math.comb(14,6)*15*math.comb(13,6)*15)
        lower=max([0]+[r['seconds'] for r in allrows if r['case']!='null' and r['status']=='UNKNOWN'])
        point=max(lower,math.exp(min(700,a+b*total)));pess=max(lower,point,math.exp(min(700,inter+steep*total)))
        inconsistent=any(r['case']!='null' and r['status']=='UNKNOWN' and math.exp(min(700,a+b*r['unknown_bits']))<r['seconds'] for r in allrows)
        independent_label='GATE_FITS' if pess*4/3600<=44 and not inconsistent else 'LONG_FEASIBLE' if point<=48*3600 and 44<pess*4/3600<=168 and not inconsistent else 'JOINT_WALL'
        if lad['failed_control']:independent_label='FAILED_CONTROL'
        assert abs(math.log(point/fr['case_seconds']))<1e-8 and abs(math.log(pess/fr['pessimistic_case_seconds']))<1e-8
        fit=dict(case_seconds=point,pessimistic_case_seconds=pess,gate_hours_two_workers=point*4/3600,pessimistic_gate_hours_two_workers=pess*4/3600)
    else:assert fr['case_seconds'] is None and fr['pessimistic_case_seconds'] is None
    assert independent_label==fr['label']
    preservation=[]
    for p in rd(D/'PINS.json')['files']:assert sha(p['path'])==p['sha256'];preservation.append(p['path'])
    for p in rd(D/'LADDER_FREEZE.json')['code']:assert sha(p['path'])==p['sha256']
    assert sha(D/'JOINT2.md')==rd(D/'LADDER_FREEZE.json')['protocol']['sha256']
    result=dict(passed=True,packets=packets,SAT_witnesses=sat,independent_forecast=fit,label=independent_label,pins_unchanged=len(preservation),seconds=time.monotonic()-tic,production_imports=False,raw_ladder_receipts_checked=True)
    (D/'CHECK.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(canon(result),flush=True)
    with (D/'MACHINE.jsonl').open('a') as f:f.write(canon(dict(stage='independent_check',seconds=result['seconds']))+'\n')
if __name__=='__main__':run()
