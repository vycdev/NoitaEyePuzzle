#!/Users/vycdev/eyeloop/venv/bin/python
"""Independent report-boundary reconstruction with explicit graph traversal."""
import collections,json,pathlib
G=pathlib.Path(__file__).resolve().parent/'generated'
def bfs(edges):
    a=collections.defaultdict(set)
    for u,v in edges:
        if u!=v:a[u].add(v);a[v].add(u)
    left=set(a);sizes=[]
    while left:
        todo=[left.pop()];n=0
        while todo:
            x=todo.pop();n+=1
            for y in a[x]:
                if y in left:left.remove(y);todo.append(y)
        sizes.append(n)
    r=sum(sizes);j=len(sizes);return [r,j,r-j]
assert bfs([])==[0,0,0] and bfs([(1,2)])==[2,1,1] and bfs([(1,2),(2,3),(1,2)])==[3,1,2]
def event(p,x,c,n,t,bad,hits,opp,r,j,m):
    floor=p>=18 and x>=13 and c>=69 and n>=119 and t>=25 and bad==0
    corner=floor and 45<=sum(hits[:32])<=95 and 144*sum(hits[:4])<=6*sum(opp[:4]) and 144*sum(hits[4:8])>=8*sum(opp[4:8])
    q=r>=363 and j>=111 and m>=252
    return q,corner,q and corner
h=[0]*64;h[4]=8;h[8]=37;o=[36]*64
assert event(18,13,69,119,25,0,h,o,363,111,252)==(True,True,True)
for i,x in enumerate((18,13,69,119,25)):
    for offset in (-1,0,1):
        v=[18,13,69,119,25];v[i]=x+offset
        assert event(*v,0,h,o,363,111,252)[1]==(offset>=0)
assert event(18,13,69,119,25,1,h,o,363,111,252)==(True,False,False)
assert event(18,13,69,119,25,0,h,o,362,111,252)==(False,True,False)
fixtures=json.loads((G/'ALLOCATION_FIXTURE.json').read_text());expected=fixtures['expected'];counts={}
for r in reversed(fixtures['rows']):
 c=counts.setdefault(r['id'],dict(n=0,Q=0,corner=0,E=0,E8low=0));c['n']+=1
 for k in ('Q','corner','E'):c[k]+=bool(r[k])
 c['E8low']+=bool(r['E'] and r['E8'] is not None and r['E8']<=.227)
assert counts==expected
(G/'BOUNDARY_REBUILD.json').write_text(json.dumps({'status':'PASS','graph':[bfs([]),bfs([(1,2)]),bfs([(1,2),(2,3)])],'floor_boundaries':'independent below/at/above','allocation_rows':len(fixtures['rows']),'reversed_allocation_identical':True},indent=2)+'\n')
print('independent graph/corner boundaries and full allocation PASS')
