"""Ciphertext-only fixed trimming and conflict selection for puzzle copies."""
from cc1071_common import *
FIELDS=['i','j','s','t','u','v','d','n','rich','literal']
class Hit(ctypes.Structure):
    _fields_=[(k,ctypes.c_int) for k in FIELDS]+[('f',ctypes.c_int*83)]
def build():
    for src,dst in [('m61_core751.cpp','frozen751.dylib'),('rt1065_native.cpp','independent.dylib')]:
        subprocess.run(['clang++','-O2','-std=c++17','-dynamiclib',str(ROOT/'scripts'/src),'-o',str(G/dst)],check=True)
def detect(packet):
    assert list(map(len,packet))==L
    data=(ctypes.c_int*sum(L))(*sum(packet,[]));out=(Hit*8192)()
    fn=ctypes.CDLL(str(G/'frozen751.dylib')).discover
    fn.argtypes=[ctypes.c_void_p,ctypes.c_void_p,ctypes.c_int]
    n=fn(data,out,8192);assert n>=0
    return [dict({k:getattr(h,k) for k in FIELDS},arrows=[[x,y] for x,y in enumerate(h.f) if y>=0],original_id=i) for i,h in enumerate(out[:n])]
def independent_detect(packet):
    data=(ctypes.c_int*sum(L))(*sum(packet,[]));lens=(ctypes.c_int*9)(*L)
    out=(ctypes.c_int*(8192*10))();maps=(ctypes.c_int*(8192*83))()
    fn=ctypes.CDLL(str(G/'independent.dylib')).detect1065
    fn.argtypes=[ctypes.c_void_p]*4+[ctypes.c_int]
    n=fn(data,lens,out,maps,8192);assert n>=0
    return [dict(zip(FIELDS,out[i*10:(i+1)*10]),arrows=[[x,maps[i*83+x]] for x in range(83) if maps[i*83+x]>=0],original_id=i) for i in range(n)]
def trim(packet,h,margin):
    q=dict(h,s=h['s']+margin,t=h['t']-margin,u=h['u']+margin,v=h['v']-margin)
    if q['s']>=q['t']:return None
    pairs=list(zip(packet[q['i']][q['s']:q['t']],packet[q['j']][q['u']:q['v']]))
    f=dict(pairs);assert len(set(f.values()))==len(f) and all(f[x]==y for x,y in pairs)
    q.update(n=len(pairs),rich=len(pairs)-len(f),literal=sum(x==y for x,y in pairs),arrows=sorted(map(list,f.items())))
    return q
def incompatible(a,b):
    if (a['i'],a['j'],a['d'])!=(b['i'],b['j'],b['d']):return False
    if max(a['s'],b['s'])>=min(a['t'],b['t']):return False
    pairs=a['arrows']+b['arrows'];f=dict(pairs)
    return len(set(f.values()))<len(f) or any(f[x]!=y for x,y in pairs)
def certify(packet,hits,rule):
    candidates=[];dropped=[]
    for h in hits:
        q=trim(packet,h,rule['margin'])
        if q is None or q['n']<rule['min_length'] or q['rich']<rule['min_rich']:
            dropped.append(dict(original_id=h['original_id'],reason='short_or_low_repeat_core'));continue
        candidates.append(q)
    edges=[(a['original_id'],b['original_id']) for a,b in itertools.combinations(candidates,2) if incompatible(a,b)]
    adj=collections.defaultdict(set)
    for a,b in edges:adj[a].add(b);adj[b].add(a)
    groups=[];seen=set()
    for a in sorted(adj):
        if a in seen:continue
        todo=[a];seen.add(a)
        for b in todo:
            for c in sorted(adj[b]-seen):seen.add(c);todo.append(c)
        groups.append(sorted(todo))
    banned=set()
    for group in groups:
        if rule['conflict']=='drop_component':banned.update(group)
        elif rule['conflict']=='longest':
            ranked=sorted((q for q in candidates if q['original_id'] in group),key=lambda h:(-h['n'],-h['rich'],h['i'],h['j'],h['s'],h['u'],h['original_id']))
            banned.update(group);banned.remove(ranked[0]['original_id'])
    for q in candidates:
        if q['original_id'] in banned:dropped.append(dict(original_id=q['original_id'],reason='inconsistent_overlap_component'))
    return dict(cores=[q for q in candidates if q['original_id'] not in banned],dropped=sorted(dropped,key=lambda x:x['original_id']),conflict_edges=edges,conflict_components=groups)
def positions(hits):
    return {(h['i'],h['j'],k,k+h['d']) for h in hits for k in range(h['s'],h['t'])}
COPIES=[(i,54+3*i,j,54+3*j,34) for i,j in itertools.combinations(range(3),2)]+[(i,50+2*(i-3),j,50+2*(j-3),34) for i,j in itertools.combinations(range(3,9),2)]
def grade(cores,text):
    cells=positions(cores);truth={(i,j,s+k,t+k) for i,s,j,t,n in COPIES for k in range(n)}
    false={c for c in cells if text[c[0]][c[2]]!=text[c[1]][c[3]]}
    return dict(certified_positions=len(cells),false_positions=len(false),true_copy_positions=len(truth),kept_true_copy_positions=len(cells&truth),false_windows=sum(any(text[h['i']][s]!=text[h['j']][s+h['d']] for s in range(h['s'],h['t'])) for h in cores),windows=len(cores),false_coordinates=sorted(map(list,false)))
def pooled(rows):
    totals={k:sum(r[k] for r in rows) for k in ['certified_positions','false_positions','true_copy_positions','kept_true_copy_positions','false_windows','windows']}
    totals.update(false_position_rate=totals['false_positions']/totals['certified_positions'] if totals['certified_positions'] else None,retention=totals['kept_true_copy_positions']/totals['true_copy_positions'],plants_with_no_false_window=sum(r['false_windows']==0 for r in rows),plants=len(rows))
    return totals
