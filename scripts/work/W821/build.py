"""Generate local variants of W790 decisions with a digit per panel and clock."""
import os
import subprocess
from pathlib import Path

here = Path(__file__).resolve().parent
gen = here.parents[2] / "generated/work_W821"
gen.mkdir(exist_ok=True, parents=True)
os.environ.update(TMPDIR=str(gen), CLANG_MODULE_CACHE_PATH=str(gen / "modules"))


def adapt(name, changes):
    src = (here.parent / "W790" / name).read_text()
    for before, after in changes:
        assert src.count(before) == 1, before
        src = src.replace(before, after)
    assert 'd.K[' not in src
    (gen / name).write_text(src)


adapt("common.h", [
    ("vector<int> K;", "vector<vector<int>> K;"),
    ("""cin>>n; K.resize(n); for(int& k:K) cin>>k;
        Y.resize(np);
        for(auto& y:Y) { cin>>n; assert(n>0 && n<=int(K.size())); y.resize(n); for(int& v:y) cin>>v; }""",
     """Y.resize(np); K.resize(np);
        for(int p=0;p<np;p++){
            cin>>n; assert(n>0 && n<=160);
            Y[p].resize(n); K[p].resize(n);
            for(int& v:Y[p]) {cin>>v; assert(v>=0 && v<N);}
            for(int& k:K[p]) {cin>>k; assert(k>=0 && k<A);}
            assert(K[p][0]==0);
        }"""),
    ("for(const auto& y:Y) {", "for(size_t p=0;p<Y.size();p++) { const auto& y=Y[p];"),
    ("result[x]+K[t+1]", "result[x]+K[p][t+1]"),
])
adapt("rows.cpp", [
    ("int up=-1, t=0, glyph=-1;", "int up=-1, t=0, glyph=-1, digit=-1;"),
    ("for(auto& ys:d.Y){", "for(size_t panel=0;panel<d.Y.size();panel++) {\n            auto& ys=d.Y[panel];"),
    ("for(int y:ys) {", """for(int y:ys) {
                // A node represents the history strictly BEFORE this y.
                int k=d.K.at(panel).at(g[p].t);
                if(g[p].digit<0) g[p].digit=k;
                assert(g[p].digit==k);"""),
    ("Vertex& v=g[p];", "Vertex& v=g[p];\n            if(v.children.empty()) continue;"),
    ("d.K[v.t]", "v.digit"),
])
adapt("segments.cpp", [
    ("for(auto& ys:d.Y) for(int t=1;t+1<int(ys.size());t++){",
     """for(size_t p=0;p<d.Y.size();++p) for(int t=1;t+1<int(d.Y[p].size());t++){
            auto& ys=d.Y[p];
            auto& ks=d.K.at(p);"""),
    ("ys[t+1],d.K[t],d.K[t+1]", "ys[t+1],ks[t],ks[t+1]"),
    ("u+d.K[t+1]", "u+ks[t+1]"), ("u+d.K[t])%A][ys", "u+ks[t])%A][ys"),
    ("if(t==0 || t==int(min", """// The divergence itself is still read with identical history.
            for(int i=0;i<=t && i<int(min(d.Y[p].size(),d.Y[q].size()));++i)
                assert(d.K.at(p)[i]==d.K.at(q)[i]);
            if(t==0 || t==int(min"""),
    ("(u+d.K[t])", "(u+d.K.at(p)[t])"),
])
for name in ("rows", "segments"):
    subprocess.run(["c++", "-O3", "-Wall", "-Wextra", "-std=c++17",
                    str(gen / (name + ".cpp")), "-o", str(gen / name)], check=True)
