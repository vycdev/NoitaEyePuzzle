"""Independent reduced-deck plaintext-class oracle and matching support audit."""
from bf1092_common import *
from ortools.sat.python import cp_model as CP
def layouts(n=5,a=2):
    out=[]
    for r in itertools.permutations(range(n),a):
        if any((p+1)%n in r for p in r):continue
        if sum((r[(j+1)%a]-r[j])%n for j in range(a))!=n:continue
        X=sorted(r);Y=sorted(set(range(n))-set(r))
        for ys in itertools.product(list(itertools.combinations(Y,2)),repeat=a):
            maps=[]
            for pair in ys:
                mm=list(range(n));x,y=X;mm[x]=y;mm[y]=x;x,y=pair;mm[x]=y;mm[y]=x
                maps+=mm
            out.append((list(r),maps))
    return out
def codec(D,r,T,source=None,cipher=None):
    out=[];n=len(D);a=len(r)
    for tape in source if source is not None else cipher:
        deck=list(D);row=[]
        for t,x in enumerate(tape):
            if source is None:
                q=deck.index(x)
                if q not in r:return None
                v=(r.index(q)-sum(z+1 for z in row[-3:]))%a;row.append(v)
            else:
                v=x;row.append(deck[r[(v+sum(z+1 for z in tape[max(0,t-3):t]))%a]])
            deck=deck[1:]+deck[:1]
            if t>=3:
                driver=tape[t-3] if source is not None else row[t-3]
                old=deck[:];deck=[old[T[driver*n+q]] for q in range(n)]
        out.append(row)
    return out
def modeled_classes(ct,passage,transport,cap=60):
    n=5;a=2;m=CP.CpModel();plain=[]
    for b,tape in enumerate(ct):plain.append([m.new_int_var(0,a-1,f'p{b}_{t}') for t in range(len(tape))])
    r=[m.new_int_var(0,n-1,f'r{j}') for j in range(a)]
    T=[m.new_int_var(0,n-1,f'T{j}') for j in range(n*a)]
    m.add_allowed_assignments(r+T,[rr+mm for rr,mm in layouts()])
    I=[m.new_int_var(0,n-1,f'I{c}') for c in range(n)];m.add_all_different(I)
    paths=[]
    for b,tape in enumerate(ct):
        state=I;states=[]
        for t,c in enumerate(tape):
            states.append(state)
            ix=m.new_int_var(0,a-1,f'ix{b}_{t}')
            m.add_modulo_equality(ix,plain[b][t]+sum(plain[b][max(0,t-3):t])+min(t,3),a)
            obs=m.new_int_var(0,n-1,f'obs{b}_{t}');m.add_element(ix,r,obs);m.add(state[c]==obs)
            nxt=[]
            for face,x in enumerate(state):
                rot=m.new_int_var(0,n-1,f'rot{b}_{t}_{face}');m.add_modulo_equality(rot,x+n-1,n)
                if t<3:nxt.append(rot)
                else:
                    at=m.new_int_var(0,n*a-1,f'at{b}_{t}_{face}');m.add(at==plain[b][t-3]*n+rot)
                    v=m.new_int_var(0,n-1,f'pos{b}_{t+1}_{face}');m.add_element(at,T,v);nxt.append(v)
            state=nxt
        paths.append(states)
    i,j,s,t,ll=passage
    for d in range(ll):m.add(plain[i][s+d]==plain[j][t+d])
    added=0
    if transport:
        mp={};rv={};iso=True
        for d in range(ll):
            c,v=ct[i][s+d],ct[j][t+d]
            if c in mp and mp[c]!=v or v in rv and rv[v]!=c:iso=False;break
            mp[c]=v;rv[v]=c
        if iso:
            eq=[]
            for d in range(-3,0):
                z=m.new_bool_var(f'context{d}');m.add(plain[i][s+d]==plain[j][t+d]).only_enforce_if(z)
                m.add(plain[i][s+d]!=plain[j][t+d]).only_enforce_if(z.negated());eq.append(z)
            gate=m.new_bool_var('context_gate');m.add(sum(eq)==3).only_enforce_if(gate)
            m.add(sum(eq)<=2).only_enforce_if(gate.negated())
            for c,v in mp.items():m.add(paths[i][s][c]==paths[j][t][v]).only_enforce_if(gate);added+=1
    flat=sum(plain,[]);classes=set();solve=CP.CpSolver();solve.parameters.num_search_workers=1
    tic=time.monotonic();calls=0
    while True:
        solve.parameters.max_time_in_seconds=max(.001,cap-(time.monotonic()-tic))
        result=solve.solve(m);calls+=1
        assert result!=CP.UNKNOWN,'REDUCED_CLASS_ORACLE_CAP'
        if result==CP.INFEASIBLE:break
        assert result in (CP.OPTIMAL,CP.FEASIBLE)
        values=tuple(solve.value(v) for v in flat);classes.add(values)
        m.add_forbidden_assignments(flat,[values])
    return classes,dict(seconds=time.monotonic()-tic,solver_calls=calls,transport_constraints=added)
def all_matchings(m,pairs):
    def go(remaining,k,images):
        if not remaining:
            if k==0:yield tuple(images)
            return
        if len(remaining)<2*k or k<0:return
        i=remaining[0];rest=remaining[1:]
        images[i]=i;yield from go(rest,k,images)
        for j in rest:
            images[i]=j;images[j]=i
            yield from go([x for x in rest if x!=j],k-1,images)
            images[j]=j
    return list(go(list(range(m)),pairs,list(range(m))))
def matching_audit():
    rng=random.Random(1088001000);tests=[]
    for m in (6,7,8):
        options=all_matchings(m,3)
        for rep in range(16):
            allowed=[rng.randrange(1,1<<m) for _ in range(m)]
            if rep<8:
                w=rng.choice(options)
                for i,v in enumerate(w):allowed[i]|=1<<v
            valid=[v for v in options if all(allowed[i]>>v[i]&1 for i in range(m))]
            support=[0]*m
            for v in valid:
                for i,j in enumerate(v):support[i]|=1<<j
            tests.append(dict(m=m,allowed=allowed,feasible=bool(valid),support=support,valid=len(valid)))
    source=ROOT/'scripts/bf1092_match_oracle.cpp'
    source.write_text('''// Exact support unit interface for the step1088 native puzzle solver.
#define main bf1092_production_main
#include "bf1092_solver.cpp"
#undef main
int main(int argc,char**argv){
 if(argc!=3)return 2;ifstream f(argv[1]);ofstream o(argv[2]);int cases;f>>cases;
 for(int k=0;k<cases;k++){int m;f>>m;Solver s;s.V=0;s.MO=0;s.RX=27*83;s.RY=s.RX+1;
  s.bankTask=27;s.matchTask=28;s.queued.resize(29);s.dom.assign(s.RY+1,ALL);
  for(int i=0;i<m;i++){unsigned v;f>>v;s.dom[i]=v;}
  bool ok=s.exactside(0,(Mask(1)<<m)-1);o<<ok;
  for(int i=0;i<m;i++)o<<" "<<(unsigned)s.dom[i];o<<"\\n";
 }return 0;
}
''')
    subprocess.run(['clang++','-O2','-std=c++17',str(source),'-o',str(G/'matching_oracle')],check=True)
    ip=G/'matching_tests.txt';op=G/'matching_results.txt'
    ip.write_text(str(len(tests))+'\n'+'\n'.join(str(t['m'])+' '+' '.join(map(str,t['allowed'])) for t in tests)+'\n')
    subprocess.run([str(G/'matching_oracle'),str(ip),str(op)],check=True)
    for row,test in zip(op.read_text().splitlines(),tests):
        values=list(map(int,row.split()));assert bool(values[0])==test['feasible']
        if test['feasible']:assert values[1:]==test['support'],('MATCHING_SUPPORT_MISMATCH',test,values)
    assert len(op.read_text().splitlines())==len(tests)
    write(G/'matching_tests.json',tests)
    return dict(cases=len(tests),exhaustive_matchings=sum(len(all_matchings(m,3)) for m in (6,7,8)),
                tests=pin(G/'matching_tests.json'),results=pin(op),source=pin(source),passed=True)
def main():
    clock('stage2_oracles_before');match=matching_audit();layout=layouts();assert len(layout)==90
    rows=[];rng=random.Random(1088002000)
    for rep in range(4):
        r,T=rng.choice(layout);D=list(range(5));rng.shuffle(D);copyword=[rng.randrange(2) for _ in range(7)]
        pt=[[rng.randrange(2)]+copyword,[rng.randrange(2),rng.randrange(2)]+copyword]
        ct=codec(D,r,T,source=pt);passage=(0,1,4,5,4)
        if rep==3:ct[1][-1]=(ct[1][-1]+1)%5
        brute=set();legal_keys=0
        for rr,mm in layout:
            for dd in itertools.permutations(range(5)):
                alt=codec(dd,rr,mm,cipher=ct)
                if alt is None:continue
                if alt[0][4:8]!=alt[1][5:9]:continue
                brute.add(tuple(sum(alt,[])));legal_keys+=1
        baseline,base_metrics=modeled_classes(ct,passage,False)
        transported,metrics=modeled_classes(ct,passage,True)
        assert brute==baseline==transported,('PLAINTEXT_CLASS_SET_MISMATCH',rep,len(brute),len(baseline),len(transported))
        rows.append(dict(case=rep,legal_keys=legal_keys,plaintext_classes=len(brute),
                         class_set_sha256=digest(sorted(brute)),baseline=base_metrics,transport=metrics))
    write(R/'ORACLES1092.json',dict(passed=True,matching=match,reduced_deck=dict(N=5,A=2,K=1,
          legal_layouts=90,initial_decks=120,legal_keys_per_case=10800,cases=rows),
          meaning='Independent exhaustive legal-key decoding vs CP-SAT latent plaintext class sets, with and without guarded passage transport. Native exact matching support separately exhaustively checked. Full-size witness controls test the production graph fork.'))
    clock('stage2_oracles_checkpoint',passed=True,matching_cases=match['cases'],class_set_cases=len(rows))
if __name__=='__main__':main()
