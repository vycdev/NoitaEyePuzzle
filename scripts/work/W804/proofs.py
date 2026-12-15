"""Export checkable contradiction trees. No numerical solution output."""
from time import process_time,monotonic
import json
import model as M
import spacing,robust,omit
from decision import decide,process


def cases(w):
    earlier=json.loads((M.OUT/'spacing.json').read_text())
    for item in earlier['eyes']['packets']['eyes']['survivors']:
        a,b=item['step'],item['offset']
        cid=item['ids'][0]
        row,_=spacing.instance(M.L.Cell(cid),a,b,w)
        yield ['affine',cid,a,b],row[-2:],item['nodes']
    for cid in M.IDS[::2]:
        stats,edges,rev,skip=robust.reduce(M.L.Cell(cid),w)
        yield ['untouched',cid],(edges,rev),10**6
    for cid,p in [(6,1),(46,3)]:
        row=omit.build(M.L.Cell(cid),w[:p]+w[p+1:])
        yield ['omit',cid,p],row[-2:],10**6


def save(records):
    files=[]
    block=[]
    def write():
        name='proof%02d'%len(files)
        M.save(name,block)
        files.append(name)
    for rec in records:
        if len(json.dumps(block+[rec]))>=990000:
            write()
            block=[]
        block.append(rec)
    if block:
        write()
    return files


if __name__=='__main__':
    M.prepare()
    t,clock=process_time(),monotonic()
    w=M.prepare(True)
    stats=[]
    records=[]
    a=b=0
    with process('print_fast') as fast,process('print_anchor') as picked:
        for i,(tag,(edges,rev),size) in enumerate(cases(w)):
            saved=None
            routes=[fast] if size<25000 else [picked,fast]
            for j,proc in enumerate(routes):
                left=1090-(process_time()-t)-max(a,b)
                assert left>0
                limit=min(5 if j==0 else 35,left/2)
                info,sol=decide(proc,30,edges,rev,(limit,limit))
                assert sol is None
                a+=info['a']
                b+=info['b']
                stats.append(dict(i=i,anchor=proc is picked,**info))
                if info['F']=='proof':
                    root,tree=proc.stdout.readline().strip().split(':')
                    assert tree.count('.')+tree.count(',')==info['checked']
                    record=dict(test=tag,roots=list(map(int,root.split())),tree=tree)
                    if saved is None or len(saved['tree'])>len(tree):
                        saved=record
                    if len(tree)<100000:
                        break
            if saved is None:
                print('pending',tag,flush=True)
            else:
                print(i,tag,len(saved['tree']),flush=True)
                records.append(saved)
    files=save(records)
    M.save('proofs',dict(files=files,stats=stats,search=a,replay=b,common=process_time()-t,
                         cases=len(records),wall=monotonic()-clock))
