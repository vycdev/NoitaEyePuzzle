#!/usr/bin/env python3
import hashlib,json,sys,time,math,itertools,collections
from pathlib import Path
import physical196 as P,observer196 as O
ROOT=P.ROOT;OUT=P.OUT

def fixtures():
    assert O.detector([[0]*23,[1]*23])[1]==[]
    x=list(range(12))*3;y=[v+20 for v in x]; cuts,h=O.detector([x,y]);assert any(z['length']==36 for z in h)
    S=[[0],[1],[2]];H=[]
    def edge(i,j,a,b):return {'i':i,'j':j,'start':0,'end':1,'other_start':0,'other_end':1,'offset':0,'length':1,'arrows':[[a,b]]}
    H=[edge(0,1,0,1),edge(1,2,1,2),edge(0,2,0,2)]
    assert O.triangles(S,H)[0]==1 and O.triangles(S,H)[1]==0
    # An explicitly inconsistent closing map produces a timed failure.
    H[2]['arrows']=[[0,3],[4,2]]
    best,bad,_,w=O.triangles(S,H);assert bad>0
    n=O.numeric([[1,2,3,4,5],[1,9,3,8,5]]+[[] for _ in range(7)]) if False else None
    return {'passage_truncation_and_window':True,'triangle_agreement':True,'timed_failure':bad}

def main():
    count=int(sys.argv[1]); fixtures_result=fixtures(); rows=[];begin=time.monotonic()
    for index,line in enumerate(open(ROOT/'pilot_packets.jsonl')):
        if index>=3*count:break
        q=json.loads(line);S=q['S'];H=O.detector(S)[1]
        assert H==q['H'],(q['trial'],q['id'],'detector',len(H),len(q['H']))
        for pt,ct,tr in zip(q['pt'],S,q['trace']):
            a=P.run(q['key'],pt); b=P.run(q['key'],pt,ct,True)
            assert a==b and a[0]==ct and a[1]==tr
        s,cert,w=O.score(S,H);s.update({k:q[k] for k in ['trial','id','language','book']});s.update({k:sum(t[k] for t in q['trace']) for k in ['guards','handoffs','restoration_swaps']})
        rows.append({'score':s,'triangle_certificate':cert,'triangle_witnesses':w,'passages':H})
        print(index,q['trial'],q['id'],flush=True)
    path=OUT/f'own_{count}.jsonl'
    with path.open('w') as f:
        for q in rows:f.write(json.dumps(q,separators=(',',':'))+'\n')
    print(json.dumps({'fixtures':fixtures_result,'packets':len(rows),'seconds':time.monotonic()-begin,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}))
if __name__=='__main__':main()
