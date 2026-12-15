// Independent decision for arbitrary coefficients chosen anew at a word.
// Insert space equations on demand, with an echelon basis in each prime field.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <string>
#include <vector>

using namespace std;
using Mask = unsigned __int128;
using Pos = array<int,9>;
constexpr int M=82, D=150;
constexpr unsigned LIMIT=2000000;
using Vec = array<int,D>;
using Row = vector<int>;
int inv[42][42]={};
int count(Mask u){return __builtin_popcountll(u)+__builtin_popcountll(u>>64);}
double cpu(){return double(clock())/CLOCKS_PER_SEC;}

struct Field {
    int p, n;
    Vec basis[9];
    int lead[9];
    // Reduce a row in input order. The spare column represents the
    // negative of the right-hand side. No rearrangement on backtracking.
    int reduce(Vec &v, int rank) const {
        for(int i=0;i<rank;i++) {
            int k=v[lead[i]];
            if(k) for(int j=0;j<=n;j++)
                v[j]=(v[j]+(p-k)*basis[i][j])%p;
        }
        for(int j=0;j<n;j++) if(v[j]) return j;
        return -1;
    }
    void add(Vec v, int pivot, int rank, int b) {
        assert(pivot>=0 && rank<9);
        v[n]=(v[n]+p-b%p)%p;
        int k=inv[p][v[pivot]];
        lead[rank]=pivot;
        for(int j=0;j<=n;j++) basis[rank][j]=v[j]*k%p;
    }
};

struct Step {
    Mask letters;
    int pos, len, sum, b;
};
using Options = vector<Step>;
struct Context {
    Field f[2];
    Vec row[2][9];
};

struct Cap{};
struct Search {
    string law;
    double deadline;
    int panels;
    Pos end;
    vector<vector<Options>> edges;
    int lengths[9][72]={}, sums[9][72]={};
    unsigned choices=0, nodes=0;
    int depth=0;
    void prepare(vector<Row> &rows) {
        panels=rows.size();
        for(int i=0;i<panels;i++) {
            const auto &v=rows[i];
            end[i]=v.size();
            edges.emplace_back(end[i]);
            for(int t=0;t<end[i];t++) {
                // Pick any possible delimiter location. A duplicate
                // inside the word would have ended it earlier.
                auto append=[&](int j,int b) {
                    int h=0;
                    Mask u=0;
                    for(int k=t;k<j;k++) {
                        int x=(v[k]+M-b)%M;
                        if(!x) return;
                        u|=Mask(1)<<x;
                        h+=x;
                    }
                    edges[i][t].push_back({u,min(end[i],j+1),j-t,h%M,b});
                };
                for(int j=t+1;j<=t+32 && j<end[i];j++) append(j,v[j]);
                if(end[i]-t<=32) for(int b=0;b<M;b++) append(end[i],b);
            }
        }
    }

    int apply(int i,int w,int q,Vec &v) const {
        int n=0;
        v[n++]=1;
        if(law=="all" || law=="both") {
            for(int j=0;j<w;j++) {
                v[n++]=sums[i][j]%q;
                if(law=="both") v[n++]=lengths[i][j]%q;
            }
        } else if(law=="length") {
            if(w) {v[n++]=sums[i][w-1]%q; v[n++]=lengths[i][w-1]%q;}
        } else {
            int h=w?sums[i][w-1]:0;
            if(law=="table" || law=="poly") {
                int dim=law=="table"?M:q;
                // One column per residue in the independent lookup table.
                for(int j=0;j<dim;j++) v[n++]=(j==h%dim);
            } else {
                assert(law=="quad" || law=="cube");
                int d=law=="quad"?2:3;
                for(int j=1;j<=d;j++) {int x=v[n-1]*h%q; v[n++]=x;}
            }
        }
        assert(n<D);
        v[n]=0;
        return n;
    }

    bool visit(const Pos &at, Mask used,int w) {
        unsigned active=0;
        for(int i=0;i<panels;i++) if(at[i]<end[i]) active|=1u<<i;
        if(!active) return true;
        depth=max(depth,w);
        ++nodes;
        if(cpu()>deadline) throw Cap{};
        Context ctx{};
        for(int k=0;k<2;k++) {
            Field &f=ctx.f[k]; f.p=k?41:2;
            for(int i=0;i<panels;i++) if(active>>i&1)
                f.n=apply(i,w,f.p,ctx.row[k][i]);
        }
        Pos next=at;
        return step(ctx,at,active,used,w,next,0,0);
    }

    bool step(Context &ctx,const Pos &at,unsigned active, Mask used,int w,
              Pos &next,int r2,int r41) {
        if(!active) return visit(next,used,w+1);
        // Use the smallest remaining domain. Check all rows for empty
        // domains at every choice. The two ranks are restored by value.
        int ranks[2]={r2,r41};
        int best=1000, who=-1;
        Vec reduced[2];
        int pivots[2]={};
        const Step *chosen[82];
        for(unsigned left=active;left;left&=left-1) {
            int i=__builtin_ctz(left);
            Vec row[2]={ctx.row[0][i],ctx.row[1][i]};
            int piv[2], residue[2];
            for(int k=0;k<2;k++) {
                const auto &f=ctx.f[k];
                piv[k]=f.reduce(row[k],ranks[k]);
                residue[k]=piv[k]<0?row[k][f.n]:-1;
            }
            const Step *options[82];
            int cnt=0;
            for(const auto &q:edges[i][at[i]]) {
                if(residue[0]>=0 && residue[0]!=q.b%2) continue;
                if(residue[1]>=0 && residue[1]!=q.b%41) continue;
                if(count(q.letters|used)>36) continue;
                options[cnt++]=&q;
                if(cnt>=best) break;
            }
            if(!cnt) return false;
            if(cnt<best) {
                best=cnt; who=i;
                copy_n(options,cnt,chosen);
                for(int k=0;k<2;k++) {reduced[k]=row[k]; pivots[k]=piv[k];}
            }
        }
        assert(who>=0 && best<=82);
        for(int j=0;j<best;j++) {
            const Step &q=*chosen[j];
            if(pivots[0]>=0 || pivots[1]>=0) {
                if(choices>=LIMIT) throw Cap{};
                choices++;
                if(choices%1024==0 && cpu()>deadline) throw Cap{};
            }
            for(int k=0;k<2;k++) if(pivots[k]>=0)
                ctx.f[k].add(reduced[k],pivots[k],ranks[k],q.b);
            next[who]=q.pos;
            lengths[who][w]=q.len;
            sums[who][w]=q.sum;
            if(step(ctx,at,active^(1u<<who),used|q.letters,w,next,
                    r2+(pivots[0]>=0),r41+(pivots[1]>=0))) return true;
        }
        return false;
    }
};
int main(int argc,char **argv) {
    assert(argc==2);
    double deadline=stod(argv[1]);
    for(int q:{2,41}) for(int x=1;x<q;x++) for(int y=1;y<q;y++)
        if(x*y%q==1) inv[q][x]=y;
    string name,law;
    int n;
    while(cin>>name>>law>>n) {
        assert(n>=1&&n<=9);
        vector<Row> rows(n);
        for(auto &v:rows) {
            int m;
            cin>>m;
            assert(m>0 && m<=140);
            v.resize(m);
            for(auto &x:v) {cin>>x;assert(x>=0&&x<M);}
        }
        Search s;
        s.law=law; s.deadline=deadline;
        s.prepare(rows);
        int ok;
        try {ok=s.visit({},0,0);} catch(Cap&) {ok=-1;}
        cout<<name<<" "<<law<<" "<<ok<<" "<<s.choices<<" "<<s.nodes<<" "<<s.depth<<" "<<cpu()<<endl;
        if(cpu()>deadline) break;
    }
}
