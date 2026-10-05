import itertools, json, sys

def connected(n,edges):
    adj={('H',i):set() for i in range(n)}
    adj.update({('T',i):set() for i in range(n)})
    for c,d in edges:
        a=('H',c);b=('T',d);adj[a].add(b);adj[b].add(a)
    seen=set();todo=[('H',0)]
    while todo:
        v=todo.pop()
        if v in seen:continue
        seen.add(v);todo.extend(adj[v]-seen)
    return len(seen)==2*n

def satisfies(words,edges,w,r):
    return all(words[c][w-r:]==words[d][:r] for c,d in edges)

def check_consequence(words,n,w,r):
    for k in range(r):
        values={words[c][w-r+k] for c in range(n)}|{words[d][k] for d in range(n)}
        if len(values)!=1:raise RuntimeError(('edge-connectivity equality consequence failed',n,w,r,k,words))
    if 2*r>=w and len(set(words))!=1:
        raise RuntimeError(('full word identity consequence failed',n,w,r,words))

def exact_construction(n,w,r,K):
    if 2*r>=w:
        return ((0,)*w,) if n==1 else None
    m=w-2*r
    if n>K**m:return None
    words=[]
    for x in range(n):
        digits=[];v=x
        for _ in range(m):digits.append(v%K);v//=K
        middle=tuple(reversed(digits))
        words.append((0,)*r+middle+(0,)*r)
    return tuple(words)

def main():
    if sys.flags.optimize:raise RuntimeError('optimized Python forbidden')
    checked_graph_word_pairs=0;connected_graphs=0
    # Exhaust all bipartite adjacency graphs and all tiny word assignments for N=2.
    n=2
    for w in range(2,5):
      for r in range(1,w):
       for K in (1,2):
        allwords=list(itertools.product(range(K),repeat=w))
        for edge_mask in range(1<<(n*n)):
            edges=[(c,d) for c in range(n) for d in range(n) if edge_mask>>(c*n+d)&1]
            conn=connected(n,edges)
            if conn:connected_graphs+=1
            for words in itertools.product(allwords,repeat=n):
                if not satisfies(words,edges,w,r):continue
                checked_graph_word_pairs+=1
                if conn:check_consequence(words,n,w,r)
    # Exhaust exact universal construction for its whole bounded menu.
    construction_cases=0
    for n in range(1,6):
      for w in range(2,7):
       for r in range(1,w):
        for K in range(1,4):
         words=exact_construction(n,w,r,K)
         if words is None:continue
         if len(set(words))!=n:raise RuntimeError(('construction collision',n,w,r,K,words))
         edges=[(c,d) for c in range(n) for d in range(n)]
         if not satisfies(words,edges,w,r):raise RuntimeError(('construction violates overlap',n,w,r,K,words))
         construction_cases+=1
    # Disconnected graph control: connectivity is essential; transitions
    # need not force all words equal when vertices remain outside components.
    words=((0,1),(1,0),(2,2));edges=((0,1),(1,0))
    if not satisfies(words,edges,2,1) or connected(3,edges) or len(set(words))!=3:
        raise RuntimeError('disconnected-graph limitation control failed')
    result={'status':'PASS','exhaustive_N2_graph_word_pairs_checked':checked_graph_word_pairs,
      'connected_graph_count_across_menus':connected_graphs,'exact_construction_cases':construction_cases,
      'disconnected_limit_control':'PASS','scope':'Literal synthetic word/graph controls only; no Eye data or numeric input read.',
      'theorem_scope':'One common injective fixed-width codebook; one common overlap r; use only observed within-body directed adjacencies; graph must connect all H_c and T_c vertices.'}
    with open('results/overlap_family_independent_design_v1/result.json','w',encoding='utf-8',newline='\n') as f:json.dump(result,f,indent=2);f.write('\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()

