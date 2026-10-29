#!/usr/bin/env python3
"""Task-owned paired physical exporter and deterministic reload validator."""
import collections, hashlib, json, math, os, statistics, subprocess, sys, time
from pathlib import Path

O=Path(__file__).resolve().parent
G=O/'generated'/'history_run'
ARMS=('K0','LF4')
CLASSES=('copied_aligned','copied_misaligned','one_copied','background')
REL=('R2','R3','different_reader')

def canon(x): return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(x): return hashlib.sha256(canon(x).encode()).hexdigest()
def select(start,n):
    en=[];fi=[];i=start
    while len(en)<n//2 or len(fi)<n//2:
        target=en if i%9<3 else fi
        if len(target)<n//2:target.append(i)
        i+=1
    return [v for pair in zip(en,fi) for v in pair]

def factory(trial):
    env=os.environ.copy();env.update(EDIT_NAMESPACE='336000000',NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',UV_THREADPOOL_SIZE='1',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'))
    p=subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'factory.cjs'),str(trial)],check=True,capture_output=True,env=env,timeout=180)
    return json.loads(p.stdout)

def validate_writes(p):
    pt=[[None]*len(s) for s in p['pt']];pro=[[None]*len(s) for s in pt];be=[[False]*len(s) for s in pt];over=[[False]*len(s) for s in pt]
    for w in p['writes']:
        i,t,v=w['body'],w['at'],w['value'];assert 0<=i<len(pt) and 0<=t<len(pt[i]);typ=w['kind']
        if typ=='base':assert pt[i][t] is None and isinstance(w['source'],int)
        elif typ=='motif':
            assert pt[i][t] is not None;pro[i][t]=[w['phrase'],w['source']]
        elif typ=='BE3':
            assert pt[i][t] is not None;over[i][t] |= pro[i][t] is not None;pro[i][t]=None;be[i][t]=True
        else:assert typ in ('fork','inherited_fork','base_edit','fixture') and pt[i][t] is not None
        pt[i][t]=v
    assert pt==p['pt'] and pro==p['provenance'] and be==p['be3'] and over==p['overwritten']

def physical(k,seq,mode,scatter=False,decode=False):
    n=len(k['deck']);R=k['read'];A=len(R);spare=next(p for p in range(n) if p not in R)
    if scatter:
        loc=[0]*n
        for pos,label in enumerate(k['deck']):loc[label]=pos
    else:deck=k['deck'][:]
    prev=None;hist=[A]*12 if mode=='K0' else [];out=[];states=[]
    for value in seq:
        if scatter:deck=[loc.index(i) for i in range(n)]
        guard=prev is not None and deck.index(prev) in R
        visible=[deck[spare] if guard and deck[p]==prev else deck[p] for p in R]
        if decode:
            j=visible.index(value);a=(sum(hist)-j)%A if mode=='LF4' else j
        else:a=value;j=(sum(hist)-a)%A if mode=='LF4' else a
        raw=R[j];effective=spare if guard and deck[raw]==prev else raw;c=deck[effective]
        assert c!=prev and c==visible[j]
        states.append({'deck':deck[:],'hist':hist[:],'prev':prev,'raw':raw,'effective':effective,'guard':guard,'selected_guard':effective!=raw,'input':a})
        out.append(a if decode else c)
        if scatter:
            inverse=[0]*n
            for new,old in enumerate(k['actions'][a]):inverse[old]=new
            loc=[inverse[x] for x in loc]
        else:deck=[deck[x] for x in k['actions'][a]]
        hist=(hist+[a])[-3:] if mode=='LF4' else (hist+[a])[-12:];prev=c
    return out,states

def depth(a,b):
    n=0
    for x,y in zip(reversed(a),reversed(b)):
        if x!=y:break
        n+=1
    return min(n,3)

def cls(a,b):
    if a is None and b is None:return 'background'
    if a is None or b is None:return 'one_copied'
    return 'copied_aligned' if a==b else 'copied_misaligned'

def div(a,b):
    n=min(len(a),len(b));return next((t for t in range(n) if a[t]!=b[t]),n)
def eligible(d,t,n):return 0<d<n and d<t<=d+32 and t<n

def relation(x,y,ret):
    di,dj=x['deck'],y['deck'];loc=[0]*len(di)
    for pos,label in enumerate(di):loc[label]=pos
    delta=[loc[label] for label in dj];ri,rj=x['effective'],y['effective']
    assert (delta[rj]==ri)==ret
    same_deck=di==dj;same_hist=x['hist']==y['hist'];same_prev=x['prev']==y['prev']
    full=same_deck and same_hist and same_prev;historical=same_deck and same_hist
    if ret: rel='R2' if full else ('R3' if ri==rj else 'different_reader')
    else: rel='absent'
    return {'relation':rel,'historical_R2':bool(ret and historical),'fixed_sites':sum(a==b for a,b in enumerate(delta)),
       'raw_equal':x['raw']==y['raw'],'effective_equal':ri==rj,'history_depth':depth(x['hist'],y['hist']),
       'history_equal':same_hist,'previous_equal':same_prev,'guard_bank':[x['guard'],y['guard']],
       'histories':[x['hist'],y['hist']],'previous':[x['prev'],y['prev']],
       'guard_selected':[x['selected_guard'],y['selected_guard']], 'raw':[x['raw'],y['raw']], 'effective':[ri,rj]}

def export(p):
    validate_writes(p);k=p['key'];traces={};outputs={}
    for arm in ARMS:
        traces[arm]=[];outputs[arm]=[]
        for seq in p['pt']:
            mode=p.get('arm_modes',{}).get(arm,arm)
            c,s=physical(k,seq,mode);cc,ss=physical(k,seq,mode,True)
            assert (c,s)==(cc,ss);assert physical(k,c,mode,True,True)[0]==seq
            traces[arm].append(s);outputs[arm].append(c)
    for i in range(len(p['pt'])):
        for a,b in zip(traces['K0'][i],traces['LF4'][i]):assert a['deck']==b['deck']
    pairs=[];rows=[];run_hist={a:collections.Counter() for a in ARMS}
    for i in range(len(p['pt'])):
      for j in range(i+1,len(p['pt'])):
        n=min(len(p['pt'][i]),len(p['pt'][j]));ds={a:div(outputs[a][i],outputs[a][j]) for a in ARMS}
        available={a:sum(eligible(ds[a],t,n) for t in range(n)) for a in ARMS}
        pair={'i':i,'j':j,'length':n,'divergence':ds,'available':available,'censored':{a:32-available[a] for a in ARMS},'grids_equal':ds['K0']==ds['LF4']};pairs.append(pair)
        for a in ARMS:
            d=ds[a];run=0
            if 0<d<n:
                for t in range(d+1,n):
                    if outputs[a][i][t]==outputs[a][j][t]:run+=1
                    elif run:run_hist[a][str(run)]+=1;run=0
                if run:run_hist[a][str(run)]+=1
        for t in range(n):
          elig={a:eligible(ds[a],t,n) for a in ARMS}
          if not any(elig.values()):continue
          return_at={a:outputs[a][i][t]==outputs[a][j][t] for a in ARMS}
          r={'i':i,'j':j,'tick':t,'class':cls(p['provenance'][i][t],p['provenance'][j][t]),
             'coords':[p['provenance'][i][t],p['provenance'][j][t]],'BE3':[p['be3'][i][t],p['be3'][j][t]],
             'overwritten':[p['overwritten'][i][t],p['overwritten'][j][t]],'plaintext_equal':p['pt'][i][t]==p['pt'][j][t], 'arms':{}}
          for a in ARMS:
            st1,st2=traces[a][i][t],traces[a][j][t]
            z=relation(st1,st2,return_at[a]);z.update({'eligible':elig[a],'return':bool(return_at[a] and elig[a]),'physical_return':return_at[a], 'lag':t-ds[a] if elig[a] else None})
            if not z['return']:z['relation']='absent';z['historical_R2']=False
            r['arms'][a]=z
          rows.append(r)
    return {'trial':p['trial'],'language':p['language'],'book':p['book'],'S':outputs,'pairs':pairs,'rows':rows,'run_hist':{a:dict(h) for a,h in run_hist.items()}}

def validate(p,x):
    assert x['trial']==p['trial']; assert len(x['pairs'])==len(p['pt'])*(len(p['pt'])-1)//2
    assert len({(z['i'],z['j']) for z in x['pairs']})==len(x['pairs'])
    assert len({(z['i'],z['j'],z['tick']) for z in x['rows']})==len(x['rows'])
    again=export(p);assert canon(again)==canon(x)
    # Reconstruct locations independently and audit each stored relation and reader.
    replay={a:[physical(p['key'],s,p.get('arm_modes',{}).get(a,a),True)[1] for s in p['pt']] for a in ARMS}
    for r in x['rows']:
        i,j,t=r['i'],r['j'],r['tick']
        assert r['class']==cls(p['provenance'][i][t],p['provenance'][j][t])
        assert r['coords']==[p['provenance'][i][t],p['provenance'][j][t]]
        for a in ARMS:
            u,v=replay[a][i][t],replay[a][j][t];z=r['arms'][a]
            loc={label:pos for pos,label in enumerate(u['deck'])}
            ri,rj=u['effective'],v['effective'];actual=u['deck'][ri]==v['deck'][rj]
            assert z['physical_return']==actual
            assert z['raw']==[u['raw'],v['raw']] and z['effective']==[ri,rj]
            assert z['histories']==[u['hist'],v['hist']] and z['previous']==[u['prev'],v['prev']]
            assert z['fixed_sites']==sum(loc[label]==pos for pos,label in enumerate(v['deck']))
            assert z['guard_bank']==[u['guard'],v['guard']] and z['guard_selected']==[u['selected_guard'],v['selected_guard']]
            if z['return']:
                same=u['deck']==v['deck'] and u['hist']==v['hist'] and u['prev']==v['prev']
                expected='R2' if same else 'R3' if ri==rj else 'different_reader'
                assert z['relation']==expected
            else:assert z['relation']=='absent'
    for a in ARMS:
        direct=0
        for pair in x['pairs']:
            i,j,n=pair['i'],pair['j'],pair['length'];d=div(x['S'][a][i],x['S'][a][j])
            direct+=sum(x['S'][a][i][t]==x['S'][a][j][t] for t in range(n) if eligible(d,t,n))
        assert direct==sum(r['arms'][a]['return'] for r in x['rows'])
        assert direct==sum(r['arms'][a]['return'] and r['arms'][a]['relation'] in REL for r in x['rows'])
    return True

def measure(x):
    z={'trial':x['trial'],'language':x['language'],'book':x['book'],'different_windows':sum(not p['grids_equal'] for p in x['pairs']),'arms':{},'transition':collections.Counter(),'signed_class':collections.Counter(),'loss_class':collections.Counter(),'gain_class':collections.Counter(),'cross':collections.Counter(),'eligibility':0}
    for a in ARMS:
        returns=[r for r in x['rows'] if r['arms'][a]['return']];total=len(returns)
        counts=collections.Counter(r['class']+'/'+r['arms'][a]['relation'] for r in returns)
        early=collections.Counter(r['class']+'/'+r['arms'][a]['relation'] for r in returns if r['arms'][a]['lag']<=8)
        z['arms'][a]={'S2':total,'E8':sum(early.values())/total if total else None,'counts':dict(counts),'early':dict(early),'lag_counts':[sum(r['arms'][a]['lag']==i for r in returns) for i in range(1,33)]}
    for r in x['rows']:
        k,l=(r['arms'][a] for a in ARMS);ka,la=k['return'],l['return']
        if k['eligible'] and l['eligible']:
            key='both' if ka and la else 'K0_only' if ka else 'LF4_only' if la else 'neither';z['transition'][key]+=1
            if ka!=la:
                c=r['class'];sgn=1 if ka else -1;z['signed_class'][c]+=sgn
                z['loss_class' if ka else 'gain_class'][c]+=1
                z['cross'][canon(['loss' if ka else 'gain',c,k['relation'],l['relation'],k['raw_equal'],l['raw_equal'],k['effective_equal'],l['effective_equal'],k['history_depth'],l['history_depth']])]+=1
        else:z['eligibility']+=int(ka)-int(la)
    assert z['arms']['K0']['S2']-z['arms']['LF4']['S2']==z['transition']['K0_only']-z['transition']['LF4_only']+z['eligibility']
    assert sum(z['signed_class'].values())==z['transition']['K0_only']-z['transition']['LF4_only']
    for k in ('transition','signed_class','loss_class','gain_class','cross'):z[k]=dict(z[k])
    return z

def summary(ms):
    out={}
    for label,part in [('pooled',ms),('en',[m for m in ms if m['language']=='en']),('fi',[m for m in ms if m['language']=='fi'])]+[(f"book:{b}",[m for m in ms if m['book']['id']==b]) for b in sorted({m['book']['id'] for m in ms})]:
      if not part:continue
      n=len(part);cell={'groups':n,'arms':{},'different_windows':sum(m['different_windows'] for m in part)}
      for arm in ARMS:
        vals=[m['arms'][arm]['S2'] for m in part];valid=[m for m in part if m['arms'][arm]['S2']]
        counts={c+'/'+r:sum(m['arms'][arm]['counts'].get(c+'/'+r,0) for m in part) for c in CLASSES for r in REL}
        ec={c+'/'+r:sum(m['arms'][arm]['early'].get(c+'/'+r,0)/m['arms'][arm]['S2'] for m in valid)/len(valid) if valid else None for c in CLASSES for r in REL}
        cell['arms'][arm]={'total_S2':sum(vals),'mean_S2':sum(vals)/n,'median_S2':statistics.median(vals),'min_S2':min(vals),'max_S2':max(vals),'class_totals':counts,'class_means':{k:v/n for k,v in counts.items()},'E8_class_mean':ec,'E8_missing':n-len(valid),'lag_totals':[sum(m['arms'][arm]['lag_counts'][i] for m in part) for i in range(32)]}
      for name in ('transition','signed_class','loss_class','gain_class','cross'):
        d=collections.Counter()
        for m in part:d.update(m[name])
        cell[name]=dict(sorted(d.items()))
      cell['eligibility']=sum(m['eligibility'] for m in part)
      gap=cell['arms']['K0']['total_S2']-cell['arms']['LF4']['total_S2'];cell['net_gap']=gap;cell['mean_gap']=gap/n
      cell['signed_class_means']={c:cell['signed_class'].get(c,0)/n for c in CLASSES}
      cell['signed_class_shares']={c:(cell['signed_class'].get(c,0)/gap if gap>0 else None) for c in CLASSES}
      assert gap==cell['transition'].get('K0_only',0)-cell['transition'].get('LF4_only',0)+cell['eligibility']
      out[label]=cell
    return out

def render(ms):
    table=summary(ms);lines=['# Frozen synthetic LF4/K0 paired S2 census','', 'All counts below are physical synthetic returns; positive signed values mean K0 minus LF4. Class means add to the common-grid difference; eligibility is a separate term. E8 uses packet-specific denominators.', '']
    for name,z in table.items():
      lines += [f"## {name}", '',f"Groups {z['groups']}; K0/LF4 S2 totals {z['arms']['K0']['total_S2']}/{z['arms']['LF4']['total_S2']}; means {z['arms']['K0']['mean_S2']:.6f}/{z['arms']['LF4']['mean_S2']:.6f}; medians {z['arms']['K0']['median_S2']}/{z['arms']['LF4']['median_S2']}; ranges {z['arms']['K0']['min_S2']}–{z['arms']['K0']['max_S2']}/{z['arms']['LF4']['min_S2']}–{z['arms']['LF4']['max_S2']}. Net K0−LF4 {z['net_gap']}; mean {z['mean_gap']:.6f}.",f"Common-grid transitions {canon(z['transition'])}; eligibility term {z['eligibility']}; differing pair windows {z['different_windows']}.",f"Signed class totals {canon(z['signed_class'])}; loss totals {canon(z['loss_class'])}; gain totals {canon(z['gain_class'])}; signed means {canon(z['signed_class_means'])}; shares {canon(z['signed_class_shares'])}.",f"K0 class totals {canon(z['arms']['K0']['class_totals'])}; LF4 class totals {canon(z['arms']['LF4']['class_totals'])}.",f"K0 E8 class means {canon(z['arms']['K0']['E8_class_mean'])} (missing {z['arms']['K0']['E8_missing']}); LF4 {canon(z['arms']['LF4']['E8_class_mean'])} (missing {z['arms']['LF4']['E8_missing']}).",'']
    return '\n'.join(lines)+'\n'

def write_bundle(path,items):
    with path.open('x') as f:
        for p,x in items:
            payload={'source':p,'export':x};f.write(canon({'payload':payload,'sha256':digest(payload)})+'\n')
def read_bundle(path):
    result=[]
    with path.open() as f:
        for line in f:
            w=json.loads(line);assert digest(w['payload'])==w['sha256'];result.append((w['payload']['source'],w['payload']['export']))
    return result

def validate_bundle(path,expected):
    items=read_bundle(path);assert [p['trial'] for p,x in items]==expected and len(set(expected))==len(expected)
    measures=[]
    for p,x in items:validate(p,x);measures.append(measure(x))
    return measures
