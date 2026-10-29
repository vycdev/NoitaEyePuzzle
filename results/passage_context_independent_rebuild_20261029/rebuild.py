#!/usr/bin/env python3
"""Frozen passage context reconstruction. No searches or plaintext operations."""
import copy, hashlib, itertools, json, os, sys, time
from collections import Counter
from pathlib import Path
from datetime import datetime, timezone
P=Path(__file__).resolve().parent
G=P/'generated'; G.mkdir(exist_ok=True)
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
KEYS=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
OP=[24,24,24,5,9,5,20,20,20]; CUT=[0,24,24,2,5,5,9,20,20]
REQ=[1,2,4,8,12,16,24,32]

def dump(p,x): Path(p).write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def load(p): return json.loads(Path(p).read_text())
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def stamp(): return datetime.now(timezone.utc).isoformat()
def sig(a):
    seen={}; out=[]
    for x in a:
        if x not in seen: seen[x]=len(seen)
        out.append(seen[x])
    return out

def kernel(a,b):
    return len(a)==len(b) and all((a[i]==a[j]) == (b[i]==b[j]) for i in range(len(a)) for j in range(i))

def direct(a,b):
    f={}; inv={}
    for x,y in zip(a,b):
        if (x in f and f[x]!=y) or (y in inv and inv[y]!=x): return False
        f[x]=y; inv[y]=x
    return len(a)==len(b)

def core_pairs(a,b,c):
    return [(a[c['start']+k],b[c['other_start']+k],c['start']+k,c['other_start']+k) for k in range(c['length'])]

def traverse(a,b,c,side):
    if side=='left':
        return [(a[c['start']-1-k],b[c['other_start']-1-k],c['start']-1-k,c['other_start']-1-k) for k in range(min(c['start'],c['other_start']))], [c['start'],c['other_start']]
    av=[len(a)-c['end'],len(b)-c['other_end']]
    return [(a[c['end']+k],b[c['other_end']+k],c['end']+k,c['other_end']+k) for k in range(min(av))],av

def conflicts(p,prior):
    x,y,i,j=p
    # All prior witnesses, in chronological order, preserve dual-conflict evidence.
    return [{'kind':typ,'current':[i,j,x,y],'prior':[ii,jj,xx,yy]} for xx,yy,ii,jj in prior for typ,yes in [('forward',x==xx and y!=yy),('inverse',y==yy and x!=xx)] if yes]

def growth(core,flank,av):
    f={}; inv={}; prior=[]
    for x,y,i,j in core: f[x]=y; inv[y]=x; prior.append((x,y,i,j))
    for n,p in enumerate(flank):
        x,y,_,_=p
        if (x in f and f[x]!=y) or (y in inv and inv[y]!=x):
            obs=conflicts(p,prior)
            obs.sort(key=lambda z: 0 if z['kind']=='forward' else 1)
            return {'length':n,'termination':{'kind':'conflict','obstructions':obs}}
        f[x]=y;inv[y]=x;prior.append(p)
    return {'length':len(flank),'termination':{'kind':'boundary','source':av[0]==len(flank),'target':av[1]==len(flank)}}

def crosses(core,flank):
    return [z for p in flank for z in conflicts(p,core)]

def literal(a,b,ia,ib,step):
    n=0
    while 0<=ia+n*step<len(a) and 0<=ib+n*step<len(b):
        i=ia+n*step;j=ib+n*step
        if a[i]!=b[j]: return {'length':n,'termination':{'kind':'mismatch','positions':[i,j],'values':[a[i],b[j]]}}
        n+=1
    i=ia+n*step;j=ib+n*step
    return {'length':n,'termination':{'kind':'boundary','positions':[i,j],'source':not 0<=i<len(a),'target':not 0<=j<len(b)}}

def row(a,b,c):
    cp=core_pairs(a,b,c); x=[p[0] for p in cp];y=[p[1] for p in cp]
    assert direct(x,y) and kernel(x,y)
    f={}; inv={}
    for xx,yy,i,j in cp:
        if xx not in f: f[xx]=[yy,i,j]; inv[yy]=[xx,i,j]
    result={'coordinate':c,'core':{'distinct':len(f),'repeats':len(x)-len(f),'literal':sum(u==v for u,v in zip(x,y)), 'source_signature':sig(x),'target_signature':sig(y),'forward':[[k,*f[k]] for k in sorted(f)],'inverse':[[k,*inv[k]] for k in sorted(inv)],'witnesses':[[i,j,xx,yy] for xx,yy,i,j in cp]},'sides':{},'literal_prefix':literal(a,b,0,0,1),'literal_preceding':literal(a,b,c['start']-1,c['other_start']-1,-1),'cuts':{'fixed':[OP[c['i']],OP[c['j']]],'detector':[CUT[c['i']],CUT[c['j']]],'after_fixed':[c['start']>=OP[c['i']],c['other_start']>=OP[c['j']]],'after_detector':[c['start']>=CUT[c['i']],c['other_start']>=CUT[c['j']]]}}
    for side in ('left','right'):
        fl,av=traverse(a,b,c,side); cg=growth(cp,fl,av); rg=growth([],fl,av); rf=fl[:rg['length']]
        obs=crosses(cp,rf)
        requests=[]
        for q in REQ:
            used=min(q,*av); part=fl[:used]; natural=list(reversed(part)) if side=='left' else part
            u=[p[0] for p in natural];v=[p[1] for p in natural]
            requests.append({'requested':q,'available':av,'used':used,'clipped':used<q,'traversal':'natural slice; left growth adjacent-outward','source_signature':sig(u),'target_signature':sig(v),'reset_compatible':direct(u,v),'core_compatible':direct(x+u,y+v)})
        result['sides'][side]={'core_growth':cg,'reset_growth':rg,'reset_core_compatible':not obs,'reset_core_obstructions':obs,'requested':requests}
    return result

def overlaps(coords):
    positions=[{(c['i'],p) for p in range(c['start'],c['end'])}|{(c['j'],p) for p in range(c['other_start'],c['other_end'])} for c in coords]
    edges=[[coords[i]['id'],coords[j]['id']] for i in range(len(coords)) for j in range(i+1,len(coords)) if positions[i]&positions[j]]
    pending=set(range(len(coords))); comps=[]
    while pending:
        stack=[min(pending)]; pending.remove(stack[0]); comp=[]
        while stack:
            i=stack.pop();comp.append(coords[i]['id'])
            nbr=[j for j in pending if positions[i]&positions[j]]
            for j in nbr: pending.remove(j);stack.append(j)
        comps.append(sorted(comp))
    union=set().union(*positions)
    return {'edges':edges,'components':comps,'coverage':{NAMES[i]:sum(k==i for k,p in union) for i in range(9)},'total':len(union)}

def atlas(bodies,coords):
    assert len(bodies)==9 and len(coords)==18 and len({c['id'] for c in coords})==18
    rows=[]
    for c in coords:
        assert c['length']==c['end']-c['start']==c['other_end']-c['other_start'] and c['offset']==c['other_start']-c['start']
        rows.append(row(bodies[c['i']],bodies[c['j']],c))
    return {'schema':'step301-v1','rows':rows,'overlap':overlaps(coords)}

def oracle_growth(cp,fl,av,include):
    prior=cp[:] if include else []
    for n,p in enumerate(fl):
        test=prior+[p]
        if not kernel([v[0] for v in test],[v[1] for v in test]):
            x,y,i,j=p; ob=[]
            for kind in ('forward','inverse'):
                for xx,yy,ii,jj in prior:
                    if (kind=='forward' and x==xx and y!=yy) or (kind=='inverse' and y==yy and x!=xx):
                        ob.append({'kind':kind,'current':[i,j,x,y],'prior':[ii,jj,xx,yy]})
            return {'length':n,'termination':{'kind':'conflict','obstructions':ob}}
        prior.append(p)
    return {'length':len(fl),'termination':{'kind':'boundary','source':av[0]==len(fl),'target':av[1]==len(fl)}}

def validate(obj,bodies,coords,eligible):
    assert set(obj)=={'schema','rows','overlap'} and obj['schema']=='step301-v1'
    assert len(obj['rows'])==len(coords)==18 and [r['coordinate'] for r in obj['rows']]==coords
    for r,c in zip(obj['rows'],coords):
        assert set(r)=={'coordinate','core','sides','literal_prefix','literal_preceding','cuts'}
        a,b=bodies[c['i']],bodies[c['j']];cp=core_pairs(a,b,c); x=[v[0] for v in cp]; y=[v[1] for v in cp]
        assert kernel(x,y); co=r['core']; pairs=list(zip(x,y))
        assert co['source_signature']==sig(x)==co['target_signature']==sig(y)
        assert co['distinct']==len(set(x)) and co['repeats']==len(x)-len(set(x)) and co['literal']==sum(u==v for u,v in pairs)
        assert co['witnesses']==[[i,j,u,v] for u,v,i,j in cp]
        assert co['forward']==[[u,v,next(i for x1,y1,i,j in cp if x1==u),next(j for x1,y1,i,j in cp if x1==u)] for u,v in sorted(set(pairs))]
        assert co['inverse']==[[v,u,next(i for x1,y1,i,j in cp if y1==v),next(j for x1,y1,i,j in cp if y1==v)] for v,u in sorted((v,u) for u,v in set(pairs))]
        if eligible: assert c['length']>=24 and co['literal']*4<=c['length'] and co['repeats']>=3 and c['start']>=CUT[c['i']] and c['other_start']>=CUT[c['j']]
        for side in ('left','right'):
            fl,av=traverse(a,b,c,side); s=r['sides'][side]
            assert s['core_growth']==oracle_growth(cp,fl,av,True)
            assert s['reset_growth']==oracle_growth(cp,fl,av,False)
            rf=fl[:s['reset_growth']['length']]; obs=[]
            for x0,y0,i0,j0 in rf:
                for x1,y1,i1,j1 in cp:
                    if x0==x1 and y0!=y1:obs.append({'kind':'forward','current':[i0,j0,x0,y0],'prior':[i1,j1,x1,y1]})
                    if y0==y1 and x0!=x1:obs.append({'kind':'inverse','current':[i0,j0,x0,y0],'prior':[i1,j1,x1,y1]})
            assert s['reset_core_obstructions']==obs and s['reset_core_compatible']==kernel(x+[p[0] for p in rf],y+[p[1] for p in rf])
            assert len(s['requested'])==8
            for q,t in zip(REQ,s['requested']):
                n=min(q,*av); z=fl[:n]; z=z[::-1] if side=='left' else z; u=[p[0] for p in z]; v=[p[1] for p in z]
                assert t=={'requested':q,'available':av,'used':n,'clipped':n<q,'traversal':'natural slice; left growth adjacent-outward','source_signature':sig(u),'target_signature':sig(v),'reset_compatible':kernel(u,v),'core_compatible':kernel(x+u,y+v)}
        assert r['literal_prefix']==literal(a,b,0,0,1) and r['literal_preceding']==literal(a,b,c['start']-1,c['other_start']-1,-1)
        assert r['cuts']=={'fixed':[OP[c['i']],OP[c['j']]],'detector':[CUT[c['i']],CUT[c['j']]],'after_fixed':[c['start']>=OP[c['i']],c['other_start']>=OP[c['j']]],'after_detector':[c['start']>=CUT[c['i']],c['other_start']>=CUT[c['j']]]}
    assert obj['overlap']==overlaps(coords)
    return True

def tables(obj):
    rows=obj['rows']; return {'lengths':dict(sorted(Counter(r['coordinate']['length'] for r in rows).items())),'core_extensions':Counter(str(r['sides'][s]['core_growth']['length']) for r in rows for s in ('left','right')),'reset_lengths':{s:[r['sides'][s]['reset_growth']['length'] for r in rows] for s in ('left','right')},'reset_terminations':Counter(r['sides'][s]['reset_growth']['termination']['kind'] for r in rows for s in ('left','right')),'reset_compatible':sum(r['sides'][s]['reset_core_compatible'] for r in rows for s in ('left','right')),'preceding':Counter(str(r['literal_preceding']['length']) for r in rows),'prefixes':[r['literal_prefix']['length'] for r in rows], 'overlap':obj['overlap']}

def independent_tables(bodies,coords):
    """Kernel-only measurements; no call to the exporter or direct map engine."""
    lengths=Counter(); core=Counter(); reset={s:[] for s in ('left','right')}; terms=Counter(); compatible=0; preceding=Counter(); prefixes=[]
    sets=[]
    for c in coords:
        a,b=bodies[c['i']],bodies[c['j']]; lengths[c['length']]+=1
        aa=a[c['start']:c['end']];bb=b[c['other_start']:c['other_end']]
        for side in ('left','right'):
            if side=='left':
                av=min(c['start'],c['other_start']); xa=[a[c['start']-1-k] for k in range(av)]; xb=[b[c['other_start']-1-k] for k in range(av)]
            else:
                av=min(len(a)-c['end'],len(b)-c['other_end']);xa=a[c['end']:c['end']+av];xb=b[c['other_end']:c['other_end']+av]
            n=0
            while n<av and kernel(aa+xa[:n+1],bb+xb[:n+1]): n+=1
            core[str(n)]+=1
            m=0
            while m<av and kernel(xa[:m+1],xb[:m+1]): m+=1
            reset[side].append(m);terms['boundary' if m==av else 'conflict']+=1
            compatible+=kernel(aa+xa[:m],bb+xb[:m])
        n=0
        while n<min(c['start'],c['other_start']) and a[c['start']-1-n]==b[c['other_start']-1-n]:n+=1
        preceding[str(n)]+=1
        n=0
        while n<min(len(a),len(b)) and a[n]==b[n]: n+=1
        prefixes.append(n)
        sets.append({(c['i'],k) for k in range(c['start'],c['end'])}|{(c['j'],k) for k in range(c['other_start'],c['other_end'])})
    edges=[[coords[i]['id'],coords[j]['id']] for i in range(len(coords)) for j in range(i+1,len(coords)) if sets[i]&sets[j]]
    groups=[{i} for i in range(len(coords))]
    for i in range(len(coords)):
        for j in range(i+1,len(coords)):
            if sets[i]&sets[j]:
                left=next(g for g in groups if i in g); right=next(g for g in groups if j in g)
                if left is not right:left.update(right);groups.remove(right)
    comps=[sorted(coords[i]['id'] for i in g) for g in groups];comps.sort(key=lambda g:g[0]);union=set().union(*sets)
    overlap={'edges':edges,'components':comps,'coverage':{NAMES[i]:sum(p[0]==i for p in union) for i in range(9)},'total':len(union)}
    return {'lengths':dict(sorted(lengths.items())),'core_extensions':core,'reset_lengths':reset,'reset_terminations':terms,'reset_compatible':compatible,'preceding':preceding,'prefixes':prefixes,'overlap':overlap}


def report(obj):
    t=tables(obj); lines=['# Step 301 context measurements','', 'Informed reconstruction; equal ciphertext patterns do not establish equal plaintext. Reset flanks are independent and cannot be added to a core.','', '```json',json.dumps(t,sort_keys=True,indent=2),'```','','| ID | core L/R | core term L/R | reset L/R | reset term L/R |','| --- | --- | --- | --- | --- |']
    for r in obj['rows']:
        l=r['sides']['left'];q=r['sides']['right'];lines.append('| %s | %s/%s | %s/%s | %s/%s | %s/%s |'%(r['coordinate']['id'],l['core_growth']['length'],q['core_growth']['length'],l['core_growth']['termination']['kind'],q['core_growth']['termination']['kind'],l['reset_growth']['length'],q['reset_growth']['length'],l['reset_growth']['termination']['kind'],q['reset_growth']['termination']['kind']))
    return '\n'.join(lines)+'\n'

def read_disk_validate(path,bodies,coords,eligible=False):
    obj=load(path);validate(obj,bodies,coords,eligible);return obj

def pilot():
    start=time.monotonic(); import synthetic_probe
    synthetic_probe.run()
    lens=[115]*8+[107]; bodies=[[k%83 for k in range(n)] for n in lens]
    coords=[]
    for k in range(18):
        i=0 if k==0 else 1+(k%8);j=1 if k==0 else 1+((k+1)%8)
        st=10 if k==0 else 35+(k%3)
        coords.append({'id':'P%02d'%(k+1),'i':i,'j':j,'start':st,'end':st+24,'other_start':st,'other_end':st+24,'offset':0,'length':24})
    out=atlas(bodies,coords); p=G/'pilot.json';dump(p,out); reload=read_disk_validate(p,bodies,coords)
    assert json.loads(json.dumps(tables(reload)))==json.loads(json.dumps(independent_tables(bodies,coords)))
    dump(G/'pilot_tables.json',independent_tables(bodies,coords));(G/'pilot_report.md').write_text(report(reload))
    dump(G/'pilot_regen.json',atlas(bodies,coords));assert sha(p)==sha(G/'pilot_regen.json')
    altered=copy.deepcopy(bodies); altered[0][9]=altered[0][10]; changed=atlas(altered,coords)
    assert [a['coordinate']['id'] for a,b in zip(out['rows'],changed['rows']) if a!=b]==['P01']
    assert report(out)!=report(changed)
    cases=[]
    def bad(name,mut):
        d=copy.deepcopy(out); mut(d); q=G/('bad_'+name+'.json');dump(q,d);digest=sha(q)
        try: read_disk_validate(q,bodies,coords)
        except (AssertionError,KeyError,ValueError,TypeError,IndexError): cases.append([name,'rejected',digest]);return
        raise AssertionError(name+' accepted')
    bad('missing',lambda d:d['rows'].pop());bad('duplicate',lambda d:d['rows'].__setitem__(1,d['rows'][0]));bad('coordinate',lambda d:d['rows'][0]['coordinate'].__setitem__('offset',8));bad('map',lambda d:d['rows'][0]['core']['forward'][0].__setitem__(1,999));bad('signature',lambda d:d['rows'][0]['core']['source_signature'].__setitem__(0,99));bad('conflict',lambda d:d['rows'][0]['sides']['left']['core_growth'].__setitem__('length',0));bad('boundary',lambda d:d['rows'][0]['sides']['right']['core_growth']['termination'].__setitem__('source',False))
    (G/'truncated.json').write_text(p.read_text()[:100])
    try: read_disk_validate(G/'truncated.json',bodies,coords);raise AssertionError('truncated accepted')
    except json.JSONDecodeError: cases.append(['truncated','rejected'])
    assert 'boundary' in report(out) and 'conflict' in report(changed)
    # Unequal boundaries, shifted starts and body swapping, including offset sign.
    aa=[8,4,5,4,9]; bb=[7,7,2,3,2,1,1]
    cc={'id':'Q','i':0,'j':1,'start':1,'end':4,'other_start':2,'other_end':5,'offset':1,'length':3}
    rr=row(aa,bb,cc); assert rr['core']['source_signature']==rr['core']['target_signature']
    swapped={'id':'Q','i':1,'j':0,'start':2,'end':5,'other_start':1,'other_end':4,'offset':-1,'length':3}
    rs=row(bb,aa,swapped)
    for side in ('left','right'):
        assert rr['sides'][side]['core_growth']['length']==rs['sides'][side]['core_growth']['length']
        assert rr['sides'][side]['reset_growth']['length']==rs['sides'][side]['reset_growth']['length']
    try: read_disk_validate(G/'no_such_file.json',bodies,coords);raise AssertionError('missing accepted')
    except FileNotFoundError: cases.append(['missing_file','rejected'])
    # Synthetic historical adapter rehearses missing/extra/different classification.
    old={'length':24,'literal':24,'legacy':1};new={'length':24,'literal':23,'new':2}
    assert compare_dict(old,new)=={'missing':['legacy'],'extra':['new'],'different':['literal']}
    ci=schema_inventory({'rows':[old]},{'rows':[new]}); assert ci['different_shared']==['/rows/0/literal'] and ci['missing_old_paths']==['/rows/0/legacy'] and ci['extra_new_paths']==['/rows/0/new']
    elapsed=time.monotonic()-start
    dump(P/'PILOT.json',{'status':'PASS','utc':stamp(),'elapsed_seconds':elapsed,'fixture_namespace':301000000,'carrier_characters':sum(lens),'rows':18,'requested_rows':288,'known_changed_rows':['P01'],'corruption_tests':cases,'twice_pilot_plus_reserve_seconds':2*elapsed+1200,'limits':'No physical-family discrimination; informed historical exposure.'})

def compare_dict(old,new):
    return {'missing':sorted(old.keys()-new.keys()),'extra':sorted(new.keys()-old.keys()),'different':sorted(k for k in old.keys()&new.keys() if old[k]!=new[k])}


def extract_cache(obj):
    """Locate the unique object containing all nine fixed names, then c1 values."""
    candidates=[]
    def visit(o):
        if isinstance(o,dict):
            if all(k in o for k in KEYS): candidates.append(o)
            for v in o.values(): visit(v)
        elif isinstance(o,list):
            for v in o:visit(v)
    visit(obj)
    if len(candidates)!=1: raise ValueError('fixed named-body container is not unique: '+str(len(candidates)))
    container=candidates[0]; bodies=[]
    for k in KEYS:
        x=container[k]
        if isinstance(x,dict) and 'c1' in x:x=x['c1']
        elif isinstance(x,dict) and 'values' in x:x=x['values']
        if isinstance(x,dict) and 'values' in x:x=x['values']
        if isinstance(x,dict) and 'c1' in x:x=x['c1']
        if not isinstance(x,list):raise ValueError('unsupported c1 layout for '+k)
        bodies.append(x[1:])
    return bodies

def target():
    cache=Path('/Users/vycdev/code/NoitaEyePuzzle-lane12/results/eye_passage_context_atlas_20261029/generated/source_cache.json')
    b=cache.read_bytes(); h=hashlib.sha256(b).hexdigest()
    if len(b)!=834847 or h!='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08':raise ValueError('INPUT FAIL: cache size/hash mismatch')
    (G/'source_cache.json').write_bytes(b)
    dump(P/'READ_RECEIPT.json',{'utc':stamp(),'source_cache_byte_loads':1,'original_input_reads':0,'bytes':len(b),'sha256':h})
    bodies=extract_cache(json.loads(b)); coords=load(P/'SELECTED_COORDINATES.json')
    cuts=[]
    for j in range(9):
        lengths=[]
        for i in range(j):
            n=0
            while n<min(len(bodies[i]),len(bodies[j])) and bodies[i][n]==bodies[j][n]:n+=1
            lengths.append(n)
        cuts.append(max(lengths,default=0))
    assert cuts==CUT,('detector cuts mismatch',cuts)
    result=atlas(bodies,coords);dump(G/'atlas.json',result)
    disk=read_disk_validate(G/'atlas.json',bodies,coords,True)
    assert json.loads(json.dumps(tables(disk)))==json.loads(json.dumps(independent_tables(bodies,coords)))
    dump(G/'tables.json',independent_tables(bodies,coords))
    (G/'report.md').write_text(report(disk))
    dump(P/'SEAL.json',{'utc':stamp(),'atlas_sha256':sha(G/'atlas.json'),'tables_sha256':sha(G/'tables.json'),'report_sha256':sha(G/'report.md'),'rows':len(disk['rows']),'flank_rows':sum(len(r['sides'][s]['requested']) for r in disk['rows'] for s in ('left','right')),'cuts':cuts,'body_lengths':list(map(len,bodies))})

def clean():
    bodies=extract_cache(load(G/'source_cache.json'));coords=load(P/'SELECTED_COORDINATES.json'); sealed=load(P/'SEAL.json')
    d=G/'clean';d.mkdir(exist_ok=True);dump(d/'atlas.json',atlas(bodies,coords));obj=read_disk_validate(d/'atlas.json',bodies,coords,True)
    assert tables(obj)==independent_tables(bodies,coords)
    dump(d/'tables.json',independent_tables(bodies,coords));(d/'report.md').write_text(report(obj))
    for key,file in [('atlas_sha256','atlas.json'),('tables_sha256','tables.json'),('report_sha256','report.md')]: assert sha(d/file)==sealed[key]
    dump(P/'CLEAN.json',{'utc':stamp(),'status':'PASS','hashes':{f:sha(d/f) for f in ('atlas.json','tables.json','report.md')},'description':'Clean serialization reuses exporter; validator uses kernel oracle and separate table builder.'})


def schema_inventory(old,new):
    def flatten(x,path=''):
        if isinstance(x,dict):
            out={}
            for k,v in x.items():out.update(flatten(v,path+'/'+str(k)))
            return out
        if isinstance(x,list):
            out={}
            for i,v in enumerate(x):out.update(flatten(v,path+'/'+str(i)))
            return out
        return {path:x}
    left,right=flatten(old),flatten(new);keys=left.keys()&right.keys()
    return {'shared_leaf_paths':len(keys),'equal_shared':sum(left[k]==right[k] for k in keys),'different_shared':[k for k in sorted(keys) if left[k]!=right[k]],'missing_old_paths':sorted(left.keys()-right.keys()),'extra_new_paths':sorted(right.keys()-left.keys())}

def compare_historical():
    oldpath=Path('/Users/vycdev/code/NoitaEyePuzzle-lane12/results/eye_passage_context_atlas_20261029/ATLAS.json')
    auditpath=Path('/Users/vycdev/code/NoitaEyePuzzle-lane12/results/eye_passage_context_atlas_20261029/INDEPENDENT_AUDIT.json')
    old=load(oldpath);audit=load(auditpath);new=load(G/'atlas.json')
    result=schema_inventory(old,new);result.update({'utc':stamp(),'old_sha256':sha(oldpath),'audit_sha256':sha(auditpath),'scope':'Literal schema paths only; differing schemas require semantic adaptation. No arbitrary conflict-witness equality claim.'})
    dump(G/'historical_schema_inventory.json',result)

if __name__=='__main__':
    {'pilot':pilot,'target':target,'clean':clean,'compare':compare_historical}[sys.argv[1]]()
