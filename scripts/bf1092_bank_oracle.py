"""Independently enumerate constrained legal banks and every membership split."""
from bf1092_common import *
def main():
    clock('bank_partition_control_before');rng=random.Random(1092001000);tests=[]
    for rep in range(24):
        # All reader domains have <=2 values. Only eight are open, so exhaust
        # their Cartesian product independently of the production bank DP.
        base=[2*j for j in range(27)];shift=rng.randrange(27)
        dom=[{v} for v in base]
        for j in rng.sample(range(27),8):dom[j].add(base[j]+1)
        dom=dom[shift:]+dom[:shift]
        banks=[]
        for row in itertools.product(*[sorted(v) for v in dom]):
            r=set(row)
            if len(r)!=27 or any((p+1)%83 in r for p in r):continue
            if sum((row[(j+1)%27]-row[j])%83 for j in range(27))!=83:continue
            X=set(sorted(r)[:14]);Y=set(sorted(set(range(83))-r)[:13]);banks.append((row,X,Y))
        assert banks
        for split in range(4):
            ax=set(range(83));ay=set(range(83));rx=set();ry=set()
            if split:
                X,Y=rng.choice(banks)[1:]
                for role,possible,required,truth in [(0,ax,rx,X),(1,ay,ry,Y)]:
                    for p in rng.sample(range(45),5):
                        if p in truth:required.add(p)
                        else:possible.discard(p)
                if split==3:rx.add(82) # impossible X role, deliberate empty case
            valid=[z for z in banks if rx<=z[1]<=ax and ry<=z[2]<=ay]
            supports=[set() for _ in range(27)];xx=set();yy=set()
            for row,X,Y in valid:
                for j,p in enumerate(row):supports[j].add(p)
                xx|=X;yy|=Y
            mask=lambda v:sum(1<<p for p in v)
            tests.append(dict(dom=list(map(mask,dom)),AX=mask(ax),AY=mask(ay),RX=mask(rx),RY=mask(ry),feasible=bool(valid),support=list(map(mask,supports)),X=mask(xx),Y=mask(yy),layouts=len(valid)))
    source=ROOT/'scripts/bf1092_bank_oracle.cpp'
    source.write_text('''// Independent bank-domain unit interface for the step1092 puzzle solver.
#define main bf1092_production_main
#include "bf1092_solver.cpp"
#undef main
Mask rd(ifstream&f){unsigned long long lo,hi;f>>lo>>hi;return Mask(lo)|(Mask(hi)<<64);}
void wr(ofstream&f,Mask v){f<<" "<<(uint64_t)v<<" "<<(uint64_t)(v>>64);}
int main(int argc,char**argv){if(argc!=3)return 2;ifstream f(argv[1]);ofstream o(argv[2]);int cases;f>>cases;
for(int t=0;t<cases;t++){Solver s;s.V=27;s.MO=27;s.RX=27+27*83;s.RY=s.RX+1;s.AX=s.RY+1;s.AY=s.AX+1;s.bankTask=27;s.matchTask=28;s.queued.resize(29);s.adj.resize(27);s.dom.assign(s.AY+1,ALL);
for(int j=0;j<27;j++){s.B[j]=j;s.dom[j]=rd(f);}s.dom[s.AX]=rd(f);s.dom[s.AY]=rd(f);s.dom[s.RX]=rd(f);s.dom[s.RY]=rd(f);
for(int a=0;a<27;a++)for(int p=0;p<83;p++)s.dom[s.mid(a,p)]=bit(p);
bool ok=s.bank();o<<ok;if(ok){for(int j=0;j<27;j++)wr(o,s.dom[j]);wr(o,s.xp);wr(o,s.yp);}o<<"\\n";}return 0;}
''')
    subprocess.run(['clang++','-O2','-std=c++17',str(source),'-o',str(G/'bank_oracle')],check=True)
    pair=lambda v:f'{v&((1<<64)-1)} {v>>64}'
    ip=G/'bank_tests.txt';op=G/'bank_results.txt'
    ip.write_text(str(len(tests))+'\n'+'\n'.join(' '.join(pair(v) for v in z['dom']+[z[k] for k in ('AX','AY','RX','RY')]) for z in tests)+'\n')
    subprocess.run([str(G/'bank_oracle'),str(ip),str(op)],check=True)
    rows=op.read_text().splitlines();assert len(rows)==len(tests)
    for row,z in zip(rows,tests):
        vals=list(map(int,row.split()));assert bool(vals[0])==z['feasible']
        if z['feasible']:
            masks=[lo+(hi<<64) for lo,hi in zip(vals[1::2],vals[2::2])]
            assert masks==z['support']+[z['X'],z['Y']],('BANK_DP_SUPPORT_MISMATCH',z,masks)
    write(G/'bank_tests.json',tests)
    write(R/'BANK_PARTITION_CONTROLS1092.json',dict(passed=True,cases=len(tests),nonempty=sum(z['feasible'] for z in tests),enumerated_legal_layouts=sum(z['layouts'] for z in tests),tests=pin(G/'bank_tests.json'),results=pin(op),source=pin(source),meaning='Exact support equality with independent Cartesian enumeration after forced/forbidden membership decisions. Positive/negative membership splits partition the unchanged legal bank family.'))
    clock('bank_partition_control_checkpoint',passed=True,cases=len(tests))
if __name__=='__main__':main()
