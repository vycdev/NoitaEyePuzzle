// Finalists with extra shifts. Orders dividing a square-free product only.
// Route A: compare inverse card positions, summed from each letter to the
// end of its word. One more variable for the unfinished last word.
#include "power.cpp"
struct Complete {
    const Frame &f;
    const U *t,*wire;
    int a,N;
    vector<Basis> systems;
    int prev[64],stop[64],value[64]{},cycle[64]{};
    int coeff[64][31]{};
    uint64_t *stats;
    double end;
    Complete(const Frame &f,int a,const U *t,const U *w,int N,uint64_t *stats,double end):
        f(f),t(t),wire(w),a(a),N(N),stats(stats),end(end) {
        int last[30]; fill_n(last,a,-1);
        for(int i=0;i<N;++i){
            int x=t[i];
            prev[i]=last[x];last[x]=i;
            int j=i;
            while(j<N && t[j]!=a-1) ++j;
            stop[i]=j;
            if(j<N) for(int h=i;h<j;++h) ++coeff[i][t[h]];
            else {
                coeff[i][a-1]=-1;
                for(int h=i-1;h>=0 && t[h]!=a-1;--h) --coeff[i][t[h]];
            }
        }
        int order=f.order;
        for(int p=2;p<=order;++p) if(order%p==0){
            systems.emplace_back(a,p);
            order/=p;
            assert(order%p);
        }
    }
    bool search(int i,const Deck &pos,int space=-1){
        if(((++stats[0])&8191)==0 && double(clock())/CLOCKS_PER_SEC>=end) throw Deadline{};
        int j=stop[i];
        for(int k=i;k<=min(j,N-1);++k){
            cycle[k]=f.origin[pos[wire[k]]];
            if(prev[k]>=0 && cycle[k]!=cycle[prev[k]]) return false;
        }
        int u=j<N?pos[wire[j]]:0;
        int limit=j<N?f.order:1, step=space<0 || j==N?1:f.len[u];
        int begin=step==1?0:(f.at[u]+step-f.at[space])%step;
        int mark[8];
        for(int d=begin;d<limit;d+=step){
            for(int z=0;z<(int)systems.size();++z) mark[z]=systems[z].h;
            bool ok=true;
            for(int k=i;k<j && ok;++k){
                value[k]=f.at[pos[wire[k]]]-d;
                int v=prev[k];
                if(v<0) continue;
                for(auto &sys:systems) if(f.len[cycle[k]]%sys.p==0){
                    Vec row{};
                    for(int h=0;h<a;++h) row[h]=(coeff[k][h]-coeff[v][h]+128*sys.p)%sys.p;
                    int rhs=(value[v]-value[k]+2*f.order)%sys.p;
                    if(!sys.add(row,rhs)) {ok=false;break;}
                }
            }
            if(ok){
                if(j+1>=N) return true;
                Deck next{};
                for(int g=0;g<f.n;++g) next[g]=f.move[d][pos[g]];
                int r=u;
                for(int x=0;x<d%f.len[u];++x) r=f.back[r];
                assert(space<0 || r==space);
                if(search(j+1,next,r)) return true;
            }
            for(int z=0;z<(int)systems.size();++z) systems[z].undo(mark[z]);
        }
        return false;
    }
};

// Route B: explicit unknown power at the start of each word. Direct deck
// gathers from frequency vectors. Use a separate modular elimination.
namespace direct {
using Equation=array<int,98>;
struct Field {
    int p,h=0,n;
    int leader[98]{},history[98]{};
    Equation basis[98];
    Field(int prime,int width):p(prime),n(width){}
    void rewind(int k){while(h>k) leader[history[--h]]=0;}
    bool put(Equation eq){
        for(int j=0;j<=n;j++) eq[j]=(eq[j]%p+p)%p;
        for(int j=n-1;j>=0;--j) if(eq[j]){
            if(!leader[j]){
                leader[j]=eq[j];
                history[h++]=j;
                basis[j]=eq;
                return true;
            }
            int u=leader[j],v=eq[j];
            for(int l=0;l<j;l++) eq[l]=(u*eq[l]+(p-v)*basis[j][l])%p;
            eq[n]=(u*eq[n]+(p-v)*basis[j][n])%p;
        }
        return !eq[n];
    }
};
struct Solve {
    int n,a,N,width,ord=1;
    const U *s,*q,*t,*w;
    int len[83]{},head[83],coord[83],first[30],location[64];
    Equation prefix[64]{};
    vector<Field> fs;
    uint64_t *stats;
    double end;
    Solve(int n,int a,int N,const U *s,const U *q,const U *t,const U *w,uint64_t *stats,double end):
        n(n),a(a),N(N),width(a),s(s),q(q),t(t),w(w),stats(stats),end(end){
        for(int j=n-1;j>=0;j--) if(!len[j]){
            int k=j,c=0;
            do {head[k]=j;coord[k]=c++;k=s[k];} while(k!=j);
            do {len[k]=c;k=s[k];} while(k!=j);
            ord=lcm(ord,c);
        }
        fill_n(first,a,-1);
        Equation z{};
        z[a-1]=1;
        for(int i=0;i<N;i++){
            int x=t[i];
            prefix[i]=z;
            if(first[x]<0) first[x]=i;
            if(x!=a-1) z[x]++;
            else {z.fill(0);z[width++]=1;}
        }
        for(int p=2,m=ord;p<=m;p++) if(m%p==0){m/=p;assert(m%p);fs.emplace_back(p,width);}
    }
    bool visit(int i,const U *deck){
        if(((++stats[1])&4095)==0 && double(clock())/CLOCKS_PER_SEC>=end) throw Deadline{};
        int k=i;
        for(;k<N;k++){
            int r=find(deck,deck+n,w[k])-deck;
            location[k]=r;
            int j=first[t[k]];
            if(k!=j) {
                int earlier=location[j];
                if(head[r]!=head[earlier]) return false;
                Equation eq{};
                for(int h=0;h<width;h++) eq[h]=prefix[k][h]-prefix[j][h];
                eq[width]=coord[r]-coord[earlier];
                for(auto &sys:fs) if(len[r]%sys.p==0 && !sys.put(eq)) return false;
            }
            if(t[k]==a-1) break;
        }
        if(k==N) return true;
        int baseline[8];
        for(int j=0;j<(int)fs.size();j++) baseline[j]=fs[j].h;
        Deck shift{},next{};
        copy_n(deck,n,shift.data());
        for(int d=0;d<ord;d++){
            Equation eq=prefix[k];
            eq[width]=d;
            bool ok=true;
            for(auto &f:fs) if(!f.put(eq)){ok=false;break;}
            if(ok){
                if(k+1==N) return true;
                for(int r=0;r<n;r++) next[r]=shift[q[r]];
                if(visit(k+1,next.data())) return true;
            }
            for(int j=0;j<(int)fs.size();j++) fs[j].rewind(baseline[j]);
            for(int r=0;r<n;r++) next[r]=shift[s[r]];
            shift=next;
        }
        return false;
    }
};
}
extern "C" int strong(const U *b,const U *s,const U *q,int n,int a,const U *t,const U *w,int N,
                      int route,uint64_t *stats,double left) {
    double end=double(clock())/CLOCKS_PER_SEC+left;
    try {
        if(!route){
            Frame f(n,b,s,q);
            Complete z(f,a,t,w,N,stats,end);
            return z.search(0,f.start);
        }
        direct::Solve z(n,a,N,s,q,t,w,stats,end);
        return z.visit(0,b);
    } catch (Deadline &) {return -1;}
}
