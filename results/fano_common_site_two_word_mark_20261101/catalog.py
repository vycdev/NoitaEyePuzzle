"""Shared literal schema and deterministic orchestration; no old kernels."""
from collections import deque
REPS=('point','plane');NAMES=('id','rho');AS=(27,30)
def group(route):
    todo=deque([route.I]);words={route.I:''};ordered=[]
    while todo:
        m=todo.popleft();w=words[m];assert len(w)<=16,'frozen BFS representative cap'
        ordered.append(m)
        for c,g in enumerate(route.G):
            n=route.mul(m,g)
            if n not in words:words[n]=w+str(c);todo.append(n)
    assert len(ordered)==168
    return [[i,route.code(m),words[m]] for i,m in enumerate(ordered)]
def masks(route,group_rows,mode):
    out={}
    for rep in REPS:
        use='point' if mode=='M1' and rep=='plane' else rep
        out[rep]=[sum(1<<q for q,z in enumerate(route.action(route.matrix(code),use,1)[:7]) if q==z) for _,code,w in group_rows]
    return out
def select(original):
    for i in range(168):
        for j in range(168):
            if (original['point'][i]&original['point'][j]).bit_count()!=(original['plane'][i]&original['plane'][j]).bit_count():return [i,j]
    return None
def boundary(kind):
    assert kind in ('empty','cap0')
    # Actual constructor has zero calls for empty input or zero allowed records.
    domain=[] if kind=='empty' else ['FULL_DOMAIN_REQUESTED']
    made=[];cap=0
    for request in domain:
        if len(made)>=cap:break
        made.append(request)
    return {'schema':'864','kind':kind,'mode':'law','complete':kind=='empty','selection':None,
            'group':[],'ranks':[],'single':[],'atlas':{},'physical':[],
            'observer':{'constructed':len(made),'requested':len(domain)},
            'decision':{'status':'EMPTY' if kind=='empty' else 'INCOMPLETE'}}
def build(route,mode):
    ranks=[[n,route.rank(route.matrix(n))] for n in range(512)]
    rows=group(route);normal=masks(route,rows,'law');actual=masks(route,rows,mode);selected=select(normal)
    assert selected is not None,'no two-word separator: dependent construction stops'
    i,j=selected;u=rows[i][2];v=rows[j][2]
    single=[[k,actual['point'][k],actual['plane'][k],76 if len(w)%76==0 else 0] for k,c,w in rows]
    atlas={};rate=2 if mode=='M2' else 1
    for rep in REPS:
        for name in NAMES:
            data=[]
            for a,ca,wa in rows:
                for b,cb,wb in rows:
                    mask=actual[rep][a]&actual[rep][b]
                    clock=76 if (rate*len(wa))%76==0 and (rate*len(wb))%76==0 else 0
                    data.append([a,b,wa,wb,len(wa),len(wb),mask,mask.bit_count(),clock,mask.bit_count()+clock])
            atlas[rep+'/'+name]=data
    fixtures=[('epsilon',''),('zero','0'),('one','1'),('01','01'),('10','10'),('zero7','0'*7),('one76','1'*76),('u',u),('v',v),('uv',u+v),('vu',v+u)]
    physical=[]
    for rep in REPS:
        for A in AS:
            for name in NAMES:
                for tag,w in fixtures:
                    physical.append({'tag':tag,'rep':rep,'A':A,'name':name,'word':w,'data':route.physical(w,A,rep,name,mode)})
    observer={'pairs_per_menu':28224,'atlas_records':112896,'physical_records':88,
       'seven_site_labels':{'id':list(range(7)),'rho':[(q**3+7)%83 for q in range(7)]},
       'bad_events':sum(p['data']['source_bad'] for p in physical),
       'bad_paths':sum(not p['data']['source_ok'] or not p['data']['law_deck'] for p in physical),
       'epsilon':sum(p['word']=='' for p in physical),
       'selected_counts':[ (actual[r][i]&actual[r][j]).bit_count() for r in REPS]}
    decision={'status':'ORIGINAL_LAW' if mode=='law' else 'TRUTHFUL_MUTANT_ORIGINAL_LAW_FAILS',
              'minimum_words':2,'separates':observer['selected_counts'][0]!=observer['selected_counts'][1],
              'single_equal':all(a.bit_count()==b.bit_count() for a,b in zip(actual['point'],actual['plane']))}
    return {'schema':'864','kind':'full','mode':mode,'complete':True,'selection':selected,
            'ranks':ranks,'group':rows,'single':single,'atlas':atlas,'physical':physical,'observer':observer,'decision':decision}
