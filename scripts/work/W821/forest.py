"""Generate W821's relaxed decisions locally from the standard W821 build.

A digit equal to A marks a free ordinary row. It is shared at equal histories.
"""
import os
import subprocess
from pathlib import Path

here = Path(__file__).resolve().parent
gen = here.parents[2] / "generated/work_W821"
dest = gen / 'forest'
dest.mkdir(exist_ok=True, parents=True)
os.environ.update(TMPDIR=str(gen),CLANG_MODULE_CACHE_PATH=str(gen / "modules"))


def adapt(name, changes):
    src = (gen / name).read_text()
    for before, after in changes:
        assert src.count(before)==1, before
        src = src.replace(before,after)
    (dest / name).write_text(src)


# This final check groups chains by their most recent free history. Once the
# permutation is complete the only local question is which starting rows
# work for ALL suffixes in each group. Also used at B's completion step.
final_check = """
    bool possible() const {
        map<vector<int>,Mask> domains;
        for(size_t p=0;p<Y.size();p++) {
            const auto& y=Y[p];
            for(int start=0;start<int(y.size());){
                int end=start+1;
                while(end<int(y.size()) && K[p][end]!=A) ++end;
                vector<int> h(y.begin(),y.begin()+start);
                Mask& rows=domains.emplace(h,start?bit(A)-1:bit(row)).first->second;
                for(Mask z=rows;z;z&=z-1){
                    int a=low(z);
                    for(int t=start;t<end;t++){
                        int x=D[a][y[t]];
                        if(x<0){rows&=~(z&-z);break;}
                        if(t+1<end) a=(result[x]+K[p][t+1])%A;
                    }
                }
                if(!rows) return false;
                start=end;
            }
        }
        return true;
    }
"""
adapt("common.h", [
    ("k>=0 && k<A", "k>=0 && k<=A"),
    ("    void output",final_check+"    void output"),
    ("""for(size_t p=0;p<Y.size();p++) { const auto& y=Y[p];
                int a=row;
                for(size_t t=0;t<y.size();++t){
                    int x=D.at(a).at(y[t]); assert(x>=0);
                    if(t+1<y.size()) a=(result[x]+K[p][t+1])%A;
                }
            }""","assert(possible());")
])

# A keeps every component. Free starts have no incoming edge. Their digit A
# adds zero mod A. Branch on residual components after the anchored ones.
adapt("rows.cpp", [
    ("if(v.up>=0) v.up=moveTo[v.up];",
     "if(v.up>=0) v.up=v.digit==A?-1:moveTo[v.up];"),
    ("if(moveTo[q]>=0) out.push_back", "if(moveTo[q]>=0 && g[q].digit!=A) out.push_back"),
    ("auto& v=g[i];\n            for(int x", "auto& v=g[i];\n            if(v.up<0) continue;\n            for(int x"),
    ("if(i && chosen[g[i].up]<0)", "if(g[i].up>=0 && chosen[g[i].up]<0)"),
    ("if(!match(fx", """if(pick.v<0 && trail.size()<g.size()){
                for(int i=1;i<n;i++)
                    if(chosen[i]<0 && g[i].up<0) pick.consider(i,domain[i]);
            }
            if(!match(fx""")
])

# B keeps every fork plus the connected run immediately following its
# emission. It also checks triples between breaks. Other chains are tested
# for each residual permutation at the leaves, with no greedy rejection.
finish = """
    bool finish(S s){
        if(!s.freeX) {
            d.row=cuts[0].picked;
            d.result.assign(s.perm,s.perm+A);
            return d.possible();
        }
        if((++d.nodes&127)==0) d.check();
        int x=low(s.freeX);
        for(Mask f=s.freeU;f;f&=f-1){
            S child=s;
            if(assign(child,x,low(f)) && finish(child)) return true;
        }
        return false;
    }
"""
adapt("segments.cpp", [
    ("auto& ks=d.K.at(p);", """auto& ks=d.K.at(p);
            if(ks[t]==A || ks[t+1]==A) continue;"""),
    ("if(b>=0 && !seen.emplace(a,b).second) continue;",
     """if(b>=0 && !seen.emplace(a,b).second) continue;
                for(int t=start+1;t<=stop && t<int(y.size());++t){
                    if(d.K[p][t]==A){stop=t;b=-1;break;}
                }"""),
    ("    bool search(S s) {", finish+"    bool search(S s) {"),
    ("""for(Mask m=s.freeX;m;m&=m-1) s.bind(low(m),low(s.freeU));
                d.row=cuts[0].picked; d.result.assign(s.perm,s.perm+A);
                return true;""","return finish(s);"),
])

for name in ("rows", "segments"):
    subprocess.run(["c++", "-O3", "-Wall", "-Wextra", "-std=c++17",
                    str(dest / (name + ".cpp")), "-o", str(gen / ("free_"+name))],check=True)
