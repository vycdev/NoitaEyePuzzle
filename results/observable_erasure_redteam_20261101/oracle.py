"""Independent table reconstruction and pair-language route; no primary outputs."""
import itertools
from collections import deque

def rebuild_tables():
    result=[]
    for u,v in ((2,2),(2,3),(3,2),(3,3)):
        for persistent in (False,True):
            n=u*v if persistent else 1+u+v
            labels=([[i//v,i%v] for i in range(n)] if persistent else
                    [[-1,-1]]+[[0,i] for i in range(u)]+[[1,i] for i in range(v)])
            trans=[];emits=[]
            for index in range(n):
                t=[];e=[]
                for a in (0,1):
                    if persistent:
                        x,y=divmod(index,v)
                        phase=y if a else x
                        target=x*v+(y+1)%v if a else ((x+1)%u)*v+y
                    else:
                        oldletter=-1 if index==0 else int(index>u)
                        oldphase=index-(u+1 if oldletter==1 else 1)
                        phase=(oldphase+1)%(v if a else u) if oldletter==a else 0
                        target=(u+1 if a else 1)+phase
                    t.append(target);e.append((u if a else 0)+phase)
                trans.append(t);emits.append(e)
            law='PC' if persistent else 'RL'
            result.append(dict(id=f'{law}{u}{v}',law=law,pools=[u,v],states=labels,alphabet=2,reset=0,T=trans,E=emits))
    for erase in (False,True):
        trans=[];emits=[]
        for s in range(6):
            q=s//2;p=s%2
            emits.append([6*p+int(q==2),6*p+2,6*p+4])
            if erase:trans.append([1-p]*3)
            else:
                x=q if q==0 else 3-q
                y=q if q==2 else 1-q
                trans.append([2*x+1-p,2*x+1-p,2*y+1-p])
        law='ER' if erase else 'P'
        result.append(dict(id=law,law=law,states=[[s//2,s%2] for s in range(6)],alphabet=3,reset=0,T=trans,E=emits))
    for code in range(256):
        bits=[(code>>(7-i))&1 for i in range(8)]
        result.append(dict(id='S'+''.join(str(b) for b in bits),law='stress',states=[0,1],alphabet=2,reset=0,T=[bits[:2],bits[2:4]],E=[bits[4:6],bits[6:]]))
    return result

def shortest_difference(m,left,right,automaton,origin):
    # Independent product reachability includes a mismatch flag and accepting states.
    root=(left,right,origin,0);todo=[root];parent={root:None};edge={}
    def word(z):
        rev=[]
        while parent[z] is not None:rev.append(str(edge[z]));z=parent[z]
        return ''.join(reversed(rev))
    for node in todo:
        x,y,g,bad=node
        if bad and g in automaton['accept']:return word(node)
        for a in range(m['alphabet']):
            z=(m['T'][x][a],m['T'][y][a],automaton['T'][g][a],int(bad or m['E'][x][a]!=m['E'][y][a]))
            if z not in parent:parent[z]=node;edge[z]=a;todo.append(z)
    return None

def oracle_panel(m,states,automaton):
    differences={}
    for x in states:
        for y in states:
            for g in range(len(automaton['T'])):
                differences[x,y,g]=shortest_difference(m,x,y,automaton,g)
    rows=[];origin=automaton['start']
    for x in states:
        for y in states:
            d=differences[x,y,origin];found=None
            if d is not None:
                queue=[(x,y,origin,'')];visited={(x,y,origin)}
                for u,v,g,w in queue:
                    if w and g in automaton['accept'] and differences[u,v,g] is None:
                        found=w;break
                    for a in range(m['alphabet']):
                        key=(m['T'][u][a],m['T'][v][a],automaton['T'][g][a])
                        if key not in visited:visited.add(key);queue.append((*key,w+str(a)))
            rows.append([x,y,d,found])
    groups=[];unassigned=set(states)
    while unassigned:
        x=min(unassigned);group=[y for y in states if differences[x,y,origin] is None]
        groups.append(group);unassigned.difference_update(group)
    return dict(domain=states,grammar=automaton,classes=groups,rows=rows)

def reconstruct():
    # Only serializer/physical trace and causal packet audit are common utilities.
    from science import audit,packets
    ms=rebuild_tables();cases=[]
    for m in ms:
        history={m['reset']:''};todo=[m['reset']]
        for s in todo:
            for a in range(m['alphabet']):
                v=m['T'][s][a]
                if v not in history:history[v]=history[s]+str(a);todo.append(v)
        r=sorted(history);panels={}
        for tag,d in [('full',list(range(len(m['states'])))),('reachable',r)]:
            panels['universal_'+tag]=oracle_panel(m,d,dict(start=0,accept=[0],T=[[0]*m['alphabet']]))
            if m['law'] in ('P','ER'):
                panels['alt_'+tag]=oracle_panel(m,d,dict(start=0,accept=[0,1],T=[[1,2,2],[2,0,2],[2,2,2]]))
        permutation=all(sorted(row[a] for row in m['T'])==list(range(len(m['states']))) for a in range(m['alphabet']))
        cases.append(dict(table=m,reachable=r,histories=[[s,history[s]] for s in r],permutation=permutation,panels=panels,audit=audit(m)))
    return dict(schema='OE815-v1',status='EXACT',cases=cases,packets=packets(ms))
