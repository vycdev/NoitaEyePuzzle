from prepare import *
from run import run

def read(name):
    blocks={}
    for line in (G/name).open():
        if line.startswith('cpu') or len(line.split())==1:
            continue
        d,s,l,i,n,*t=map(int,line.split())
        assert len(t)==n and (d,s,l,i) not in blocks
        blocks[d,s,l,i]=t
    return blocks

def validate():
    all_blocks=read('independent.log')
    assert len(all_blocks)==1192 and sum(map(len,all_blocks.values()))==2943537
    shared=read('phases')
    assert len(shared)==198
    for b,t in shared.items():
        assert set(t)<=set(all_blocks[b])
    for dr,id,b,p,*rest in json.loads((O/'rebuild.json').read_text())['cells']:
        rows=[v for (d,s,l,i),v in all_blocks.items() if d==dr and i==id]
        assert len(rows)==b and sum(map(len,rows))==p
    print('independent validated',len(all_blocks),sum(map(len,all_blocks.values())))

if __name__=='__main__':
    run('independent',150)
    validate()
