from arcs import packet, load_books, menu, LENGTHS, physical, OUT, BULK
from test import ALPHABET, replay
import subprocess,json
palette=list(range(30))+[ALPHABET.index(z) for z in '''.,!?"'-:;()''']
assert len(set(palette))==41
prefix=' '.join(map(str,palette))+'\n'

def controls():
    books=list(load_books().values())
    tests=[]
    for j,(name,(u,v,s,h)) in enumerate(menu()):
        for malformed in (False,True):
            wire=[]
            for k,n in enumerate(LENGTHS):
                x=list(books[(j+k)%2][k+1][:n])
                for i in range(10,n,13):
                    x[i]=palette[30+(i+k)%11]
                if malformed:
                    x[17]=9*k
                wire.append(replay(x,name,False))
            tests.append(' '.join(map(str,[int(h=='x'),s,*u,*v]))+'\n'+packet(wire))
    out=subprocess.check_output([BULK/'punctuation','test'],text=True,
                                input=prefix+str(len(tests))+'\n'+''.join(tests))
    assert len(out.splitlines())==144
    for i,line in enumerate(out.splitlines()):
        row=list(map(int,line.split()))
        if i%2:assert row[1]==0
        else:assert row==[1,1,84,84,84,84,1]
    return len(tests)

def main():
    ctrl=controls()
    print(ctrl,flush=True)
    data=prefix+packet(physical()[0])
    run=subprocess.run([BULK/'punctuation'],input=data,text=True,capture_output=True,check=True)
    rows=[list(map(int,l.split())) for l in run.stdout.splitlines()]
    assert len(rows)==24
    prev=json.loads((OUT/'arcs.json').read_text())['rows']
    assert all(r[0]==22143 and r[2]==p[-1] for r,p in zip(rows,prev))
    doc=dict(controls=ctrl,runtime=run.stderr.strip(),palette=palette,rows=rows,
             fields=['schedules','all_nine','eligible_triples','palette_triples','pooled_triples',
                     'each_triples','schedules_with_each'],
             totals=[list(map(sum,zip(*rows[i::2]))) for i in range(2)])
    print(doc['runtime'],rows[:2],doc['totals'])
    (OUT/'punctuation.json').write_text(json.dumps(doc,indent=2)+'\n')
if __name__=='__main__':main()
