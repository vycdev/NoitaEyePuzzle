from joint_bound import *
from native import encode

class Mover(Family):
    def run(self,masks,steps=50000,rep=0,start=None):
        frame=self.frame
        partition=masks+[1<<v for v in range(9) if not any(m>>v&1 for m in masks)]
        assert sum(partition)==511 and all(m in self.groups for m in partition)
        if start is None:start=OUT/f'{frame}_flex.json'
        fixed=json.loads(start.read_text())['fixed']
        anchors=[sum(1<<int(v) for v,c in fixed.items() if c==a) for a in range(self.k)]
        choices=sorted({c for c,u,v in self.rows}|set(anchors))
        key=seed(frame+'move'+str(masks),rep).getrandbits(31)
        data=f'{self.k} {len(partition)} {len(choices)} {key} {steps} 160\n'+encode(self.m)
        for mask in partition:
            h=self.groups[mask]
            data+=encode(sum(1<<v for v in h))+''.join(encode(h[v]) for v in sorted(h))
        data+=''.join(encode(c) for c in choices)+' '.join(str(choices.index(c)) for c in anchors)+'\n'
        tic=time.perf_counter()
        p=subprocess.run([TMP/'local'],input=data,text=True,check=True,capture_output=True)
        if steps==0:return int(p.stderr.split()[0])
        print(frame,masks,p.stderr.strip(),round(time.perf_counter()-tic,2),flush=True)
        if not p.stdout:return
        plan,*slots=[list(map(int,line.split())) for line in p.stdout.splitlines()]
        fixed={v:j for j,a in enumerate(plan) for v in bits(choices[a])}
        tables=[{str(v):slots[next(j for j,m in enumerate(partition) if m>>i&1)][v] for v in set(s)-set(fixed)}
                for i,s in enumerate(self.x)]
        out=dict(fixed=fixed,tables=tables,r=83-len(fixed),partition=partition,rep=rep,steps=steps,start=start.name)
        assert replay_tables(self.x,out)==83-len(fixed)
        print('FOUND',frame,partition,flush=True)
        path=TMP/f'{frame}_move_{"_".join(map(str,masks))}.json'
        path.write_text(json.dumps(out)+'\n')
        return path
if __name__=='__main__':
    f=Mover(sys.argv[1])
    for arg in sys.argv[3:]:
        f.run(list(map(int,arg.split(','))),int(sys.argv[2]))
