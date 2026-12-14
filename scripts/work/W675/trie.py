"""Fresh packet from supplied tables and preliminary F6 status flags."""
import json
import screen as s
import replay as r
from product import banks
from timing import DIR

def packet(physical):
    pending=json.loads((DIR/'product0.json').read_text())['joint_unknown']
    data=r.inputs()[0] if physical else s.messages()[0]
    tables={tag:(g,read,actions) for g,tag,read,actions in banks(physical)}
    path=DIR/('trie'+str(int(physical))+'.in')
    with path.open('w') as f:
        for group,tag,dk,frame in pending:
            g,read,actions=tables[tag]
            assert group.startswith(g)
            rows=sorted(set(actions))
            print(group,tag,dk,frame,len(read),len(rows),int(group.endswith('_safe')),file=f)
            print(*sorted(read),file=f)
            for q in rows:
                print(*q,file=f)
            for msg in data:
                if physical:
                    d,ct=r.reset(r.D if dk=='D' else r.X,frame,msg)
                    norm=[d.index(c) for c in ct]
                else:
                    d=s.frame(s.D if dk=='D' else s.I,frame,msg[0])
                    ct=msg[int(frame!='include'):]
                    norm=ct.translate(s.inverse(d).ljust(256,b'\0'))
                assert bytes(d[j] for j in norm)==bytes(ct)
                print(len(norm),*norm,file=f)
    return path.read_bytes()

if __name__=='__main__':
    a=packet(False)
    assert a==packet(True)
    print(len(a),s.sha(a))
