// Two independent affine indices. Unordered pair coverage, with the
// identical-endpoint actions counted as one. No letter variables.
#include "multiple.cpp"
#include <bitset>
namespace {
constexpr int MAX_F=N*N;
using Bits=bitset<MAX_F>;
struct Event {
    int t,h,r,v;
};
struct Families{
    Input p;
    int n;
    vector<Event> nodes;
    vector<Deck> tap;
    vector<Bits> clauses;
    Families(int n,int H,int L,const Byte*b,const Byte*s,const Byte*q,const Byte*w):
        p(n,H,L,b,s,q,w),n(n){
        for(int t=0;t<L;t++) for(int h=0;h<H;h++) if(p.rep[t][h]==h){
            int v=p.where[p.row[h][t]];
            nodes.push_back({t,h,p.step[t][v],v});
        }
        // Which intercepts can touch a path? Construct once per slope.
        vector<Bits> change(nodes.size()),land(nodes.size());
        for(int a=0;a<n;a++){
            for(int c=0;c<n;c++){
                Deck f{};
                for(int r=0;r<n;r++) f[r]=q[(a*r+c)%n];
                tap.push_back(f);
            }
            Wide path[9][T]{};
            for(int h=0;h<H;h++) for(int t=0;t<L;t++){
                Wide hit=t?path[h][t-1]:0;
                int x=p.where[p.row[h][t]];
                Wide back=t?path[h][t-1]:0;
                int y=p.step[t][x];
                for(int j=0;j<t;j++){
                    int r=p.step[j][p.where[p.row[h][j]]];
                    x=p.inv[x];
                    hit|=bit((p.index[x]+a*(n-r))%n);
                    int k=t-1-j,orig=p.where[p.row[h][k]];
                    int earlier=find(p.back[k].begin(),p.back[k].begin()+n,orig)-p.back[k].begin();
                    int slot=find(q,q+n,y)-q;
                    back|=bit((slot-a*earlier+n*n)%n);
                    y=s[y];
                }
                assert(hit==back && p.b[y]==p.row[h][t]);
                path[h][t]=hit;
            }
            for(size_t e=0;e<nodes.size();e++){
                auto [t,h,r,v]=nodes[e];
                for(int c=0;c<n;c++){
                    int F=a*n+c;
                    if(path[h][t]&bit(c)) change[e].set(F);
                    if(s[tap[F][r]]==r) land[e].set(F);
                    assert(land[e].test(F)==(p.inv[r]==tap[F][r]));
                }
            }
        }
        // If neither tap touches either prefix or the unsafe landing,
        // both readers are forced and that unsafe landing is inevitable.
        for(size_t i=0;i<nodes.size();i++) for(size_t j=0;j<nodes.size();j++)
            if(s[nodes[j].r]==nodes[i].r){
                auto mask=change[i]|change[j]|land[i];
                if(mask.count()!=tap.size()) clauses.push_back(mask);
            }
        sort(clauses.begin(),clauses.end(),[](auto &x,auto &y){return x.count()<y.count();});
    }
    // A temporal sequence of optional swaps in coordinates that remove S.
    // Once a slot is touched, compare the support with a separate physical
    // slot traversal using the possible preceding readers as the move set.
    bool fast(const Deck&A,const Deck&B) const{
        Wide seen[9]{},R[9][T];
        struct Links{Byte cnt,x[6],y[6];};
        Links edges[9][T];
        Wide forced=0,avoid=0;
        for(auto [t,h,r,v]:nodes){
            Wide sites=bit(r);
            if(seen[h]&bit(v)){
                Wide poss=bit(v),phys=poss;
                for(int i=0;i<t;i++){
                    int u=p.rep[i][h];
                    const Links &g=edges[u][i];
                    Wide next=poss;
                    for(int j=0;j<g.cnt;j++){
                        if(poss&bit(g.x[j])) next|=bit(g.y[j]);
                        if(poss&bit(g.y[j])) next|=bit(g.x[j]);
                    }
                    poss=next;
                    Wide moved=0;
                    for(Wide k=phys;k;k&=k-1) moved|=bit(p.inv[first(k)]);
                    phys=moved;
                    for(Wide k=R[u][i];k;k&=k-1){
                        int slot=first(k);
                        int x=A[slot],y=B[slot];
                        if(moved&bit(x)) phys|=bit(y);
                        if(moved&bit(y)) phys|=bit(x);
                    }
                }
                sites=0;
                for(Wide m=poss;m;m&=m-1) sites|=bit(p.step[t][first(m)]);
                assert(phys==sites);
                if(sizeOf(sites)>6) return false;
            }
            R[h][t]=sites;
            if(single(sites)){
                forced|=sites;
                if(p.s[A[r]]!=r && p.s[B[r]]!=r) avoid|=bit(p.inv[r]);
                if(forced&avoid) return true;
            }
            // Each equal prefix has a representative in nodes. Later
            // children copy the parent's touched coordinates on demand.
            auto &g=edges[h][t];
            g.cnt=0;
            Wide hit=seen[h];
            for(Wide m=sites;m;m&=m-1){
                int j=first(m);
                if(A[j]==B[j]) continue;
                int x=p.back[t+1][A[j]],y=p.back[t+1][B[j]];
                assert(p.step[t+1][x]==A[j] && p.step[t+1][y]==B[j]);
                g.x[g.cnt]=x; g.y[g.cnt++]=y;
                hit|=bit(x)|bit(y);
            }
            for(int row=h;row<p.H;row++) if(p.rep[t][row]==h) seen[row]=hit;
        }
        return false;
    }
    bool check(int a,int c,const Byte *path=nullptr) const{
        for(auto &m:clauses) if(!m[a] && !m[c]) return false;
        if(fast(tap[a],tap[c])) return false;
        Bound t(p,bit(1));
        return !t.test(path,tap[a].data(),tap[c].data());
    }
    int solve(int *z,int *res,int cap) const{
        int left=0,nt=int(tap.size());
        Bits all;
        for(int j=0;j<nt;j++) all.set(j);
        vector<uint64_t> chunks((nt+63)/64,0);
        // Diagonal: every choice is identity after the common gather.
        if(check(0,0)){res[0]=res[1]=0;left++;}
        else z[0]++;
        for(int i=0;i<nt;i++){
            Bits possible=all;
            all.reset(i);possible.reset(i);
            for(auto &m:clauses) if(!m[i]) possible&=m;
            z[0]+=nt-1-i-int(possible.count());
            // Extract surviving indices in words, ignoring all rejected pairs.
            static_assert(sizeof(Bits)>=(MAX_F+7)/8);
            for(size_t block=i/64;block<chunks.size();block++){
                // C++ bitset has no mandated memory layout. Instead
                // of casting it, use a mask of the next 64 elements.
                uint64_t word=0;
                int start=int(block)*64;
                for(int j=start;j<min(nt,start+64);j++) word|=uint64_t(possible.test(j))<<(j-start);
                for(;word;word&=word-1){
                    int j=start+__builtin_ctzll(word);
                    assert(j>i);
                    if(fast(tap[i],tap[j])) {z[1]++;continue;}
                    Bound bound(p,bit(1));
                    if(bound.test(nullptr,tap[i].data(),tap[j].data())){z[2]++;continue;}
                    if(left<cap){res[left*2]=i;res[left*2+1]=j;}
                    left++;
                }
            }
        }
        return left;
    }
};
}
extern "C" int affine(int n,int h,int L,const Byte*b,const Byte*s,const Byte*q,const Byte*w,
                      int *z,int *res,int cap,const Byte *known,int a,int c){
    Families fam(n,h,L,b,s,q,w);
    if(known) return fam.check(a,c,known);
    return fam.solve(z,res,cap);
}
