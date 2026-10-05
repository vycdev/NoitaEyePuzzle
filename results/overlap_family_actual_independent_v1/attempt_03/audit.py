import hashlib,json,sys
from collections import defaultdict,deque

INPUT='scratch/luna_first_eight_input_v1.json'
ROOT_RESULT='results/overlap_family_actual_v1/result.json'
EXPECTED_INPUT='f53291ab7cb87338f99a9e7c7e53cb1f5b05b6c41fa726fe187287cc8c90d8aa'
EXPECTED_RESULT='d808ec32fb4cd31f04211aa2f440d9666396cf8dc6b7fba13abd402a2e451f82'
ILLUSTRATIONS=[(2,1),(3,1),(3,2),(4,1),(5,2),(6,3),(8,3),(9,4),(12,1),(12,6)]

def dsu_make():
    parent={};rank={}
    def add(x):
        if x not in parent:parent[x]=x;rank[x]=0
    def find(x):
        add(x)
        while parent[x]!=x:
            parent[x]=parent[parent[x]];x=parent[x]
        return x
    def union(a,b):
        x=find(a);y=find(b)
        if x==y:return False
        if rank[x]<rank[y]:x,y=y,x
        parent[y]=x
        if rank[x]==rank[y]:rank[x]+=1
        return True
    return parent,find,union

def graph_for(edges,n):
    adj={('H',i):set() for i in range(n)}
    adj.update({('T',i):set() for i in range(n)})
    for c,d in edges:
        adj[('H',c)].add(('T',d));adj[('T',d)].add(('H',c))
    seen=set();comps=[]
    for start in adj:
        if start in seen:continue
        comp=set();q=[start]
        while q:
            v=q.pop()
            if v in comp:continue
            comp.add(v);seen.add(v);q.extend(adj[v]-comp)
        comps.append(comp)
    return adj,comps

def certificate_candidates(obj):
    out=[]
    def walk(x,path='root'):
        if isinstance(x,dict):
            for k,v in x.items():
                key=str(k).lower().replace('_','').replace('-','')
                if isinstance(v,list) and len(v)==165 and ('span' in key or 'cert' in key or 'tree' in key):out.append((path+'.'+str(k),v))
                walk(v,path+'.'+str(k))
        elif isinstance(x,list):
            for i,v in enumerate(x):walk(v,path+f'[{i}]')
    walk(obj)
    return out

def rec_fields(item):
    if isinstance(item,dict):
        d={str(k).lower().replace('_','').replace('-',''):v for k,v in item.items()}
        body=next((d[k] for k in ('body','bodyname','stream','source','bodyindex','streamindex') if k in d),None)
        pos=next((d[k] for k in ('position','index','leftposition','tokenindex','offset','transitionindex') if k in d),None)
        left=next((d[k] for k in ('left','from','c','previous','leftlabel','sourceLabel'.lower()) if k in d),None)
        right=next((d[k] for k in ('right','to','d','current','rightlabel','targetlabel') if k in d),None)
        if (left is None or right is None) and isinstance(d.get('edge'),(list,tuple)) and len(d['edge'])==2:left,right=d['edge']
        if (left is None or right is None) and isinstance(d.get('labels'),(list,tuple)) and len(d['labels'])==2:left,right=d['labels']
        return body,pos,left,right
    if isinstance(item,(list,tuple)) and len(item)>=4:
        # Frozen positional convention is body-name, zero-based left-token position, from-label, to-label.
        return item[0],item[1],item[2],item[3]
    return None,None,None,None

def body_index(body,body_names):
    if isinstance(body,int):return body if 0<=body<len(body_names) else None
    try:return body_names.index(body)
    except ValueError:return None

def main():
    if sys.flags.optimize:raise RuntimeError('optimized Python forbidden')
    ih=hashlib.sha256(open(INPUT,'rb').read()).hexdigest()
    if ih!=EXPECTED_INPUT:raise RuntimeError(('input hash mismatch',ih,EXPECTED_INPUT))
    rh=hashlib.sha256(open(ROOT_RESULT,'rb').read()).hexdigest()
    if rh!=EXPECTED_RESULT:raise RuntimeError(('root result hash mismatch',rh,EXPECTED_RESULT))
    data=json.load(open(INPUT,encoding='utf-8'))
    result=json.load(open(ROOT_RESULT,encoding='utf-8'))
    rows=data['body_rows'];names=[x[0] for x in rows];bodies=[x[1] for x in rows]
    if len(rows)!=8 or sorted(set(x for b in bodies for x in b))!=list(range(83)):
        raise RuntimeError('input shape/label census mismatch')
    occurrences=[]
    for bi,(name,b) in enumerate(zip(names,bodies)):
        for p,(c,d) in enumerate(zip(b,b[1:])):occurrences.append((name,p,c,d))
    directed={(c,d) for _,_,c,d in occurrences}
    _,components=graph_for(directed,83)
    if len(occurrences)!=906 or len(directed)!=764 or len(components)!=1:
        raise RuntimeError(('independent graph metrics mismatch',len(occurrences),len(directed),len(components)))
    candidates=certificate_candidates(result)
    if len(candidates)!=1:raise RuntimeError(('expected unique saved 165-edge certificate list',[(p,len(e)) for p,e in candidates]))
    cert_path,cert=candidates[0]
    exact_occ={(n,p):(c,d) for n,p,c,d in occurrences}
    checked=[]
    for item in cert:
        body,pos,left,right=rec_fields(item)
        bi=body_index(body,names)
        if bi is None or not isinstance(pos,int):raise RuntimeError(('certificate edge missing body/position',item))
        key=(names[bi],pos)
        if key not in exact_occ:raise RuntimeError(('certificate position invalid',item))
        actual=exact_occ[key]
        if left is not None and right is not None and (left,right)!=actual:raise RuntimeError(('certificate labels mismatch',item,actual))
        checked.append(actual)
    # Every saved certificate record must identify an observed adjacency by its named body and position.
    cert_edges={(c,d) for c,d in checked}
    if len(cert)!=165 or len(cert_edges)!=165:raise RuntimeError(('certificate is not 165 distinct adjacency edges',len(cert),len(cert_edges)))
    _,treecomps=graph_for(cert_edges,83)
    if len(treecomps)!=1 or any(len(c)!=166 for c in treecomps):raise RuntimeError('certificate does not span all 166 H/T vertices')
    parent,find,union=dsu_make()
    for v in [('H',i) for i in range(83)]+[('T',i) for i in range(83)]:find(v)
    for c,d in cert_edges:
        if not union(('H',c),('T',d)):raise RuntimeError('certificate contains a cycle')
    # Union the actual fixed-width word-position equalities for the frozen illustration menu.
    examples=[]
    for w,r in ILLUSTRATIONS:
        p,find,union=dsu_make()
        for c,d in directed:
            for k in range(r):union((c,w-r+k),(d,k))
        border_ok=all(len({find((c,j)) for c in range(83)})==1 for j in list(range(r))+list(range(w-r,w)))
        m=max(0,w-2*r)
        covered_ok=(2*r<w or all(len({find((c,j)) for c in range(83)})==1 for j in range(w)))
        middle_free=all(len({find((c,j)) for c in range(83)})==83 for j in range(r,w-r))
        if not border_ok or not covered_ok or (m>0 and not middle_free):raise RuntimeError(('illustration DSU theorem check failed',w,r,border_ok,covered_ok,middle_free))
        kmin=1 if m==0 else next(k for k in range(1,84) if k**m>=83)
        examples.append({'width':w,'overlap':r,'middle_positions':m,'injective_possible_for_N83':'no' if m==0 else 'yes iff K^m>=83','minimum_K':None if m==0 else kmin,'boundary_label_independent':border_ok,'middle_slots_independent':middle_free,'all_coordinates_label_independent':covered_ok})
    out={'status':'PASS','input_sha256':ih,'root_result_sha256':rh,'body_count':len(rows),'label_count':83,'within_body_adjacency_occurrences':len(occurrences),'distinct_directed_adjacencies':len(directed),'bipartite_vertices':166,'bipartite_components':len(components),'certificate_path':cert_path,'certificate_records':len(cert),'certificate_distinct_edges':len(cert_edges),'certificate_edges_source_position_verified':len(checked),'certificate_spans_all_vertices':True,'certificate_acyclic':True,'illustrations':examples,'scope':'First-eight projection only, no ninth; independent DSU/BFS; no producer import.'}
    with open('results/overlap_family_actual_independent_v1/result.json','w',encoding='utf-8',newline='\n') as f:json.dump(out,f,indent=2);f.write('\n')
    print(json.dumps(out,indent=2))
if __name__=='__main__':main()


