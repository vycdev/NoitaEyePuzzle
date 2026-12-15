// Necessary constraints on a fixed supplied excerpt, allowing all S powers.
// Route A: advance inverse positions at spaces, one sparse modular basis
// with rollback and equations on successive occurrences.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <numeric>
#include <vector>
#include <cstring>
using namespace std;
using U=uint8_t;
using Deck=array<U,83>;
using Vec=array<U,32>;
struct Deadline {};
struct Frame {
    int n,order=1,big=0,mod=0;
    Deck len{},origin{},at{},index{},back{},inv{},start{};
    vector<Deck> move;
    Frame(int n,const U *b,const U *s,const U *q): n(n) {
        for(int i=0;i<n;++i){
            back[s[i]]=i; inv[q[i]]=i; start[b[i]]=i;
        }
        for(int j=0;j<n;++j) if(!len[j]){
            int k=j,t=0;
            do {
                at[k]=t++;
                origin[k]=j;
                k=s[k];
            } while(k!=j);
            do {len[k]=t; k=s[k];} while(k!=j);
            order=lcm(order,t);
            big=max(big,t);
        }
        for(int p=2,h=big;p<=h;++p) while(h%p==0){mod=p;h/=p;}
        assert(order<=500 && mod>0 && mod<83);
        move.resize(order);
        for(int i=0;i<n;++i){
            int k=i;
            for(int j=0;j<order;++j){
                move[j][i]=inv[k];
                k=back[k];
            }
        }
    }
};
struct Basis {
    int a,p,h=0;
    Vec rows[30];
    int stack[31]{}, lead[31]{}, reciprocal[84]{};
    Basis(int a,int p):a(a),p(p) {
        for(int i=1;i<p;++i) for(int j=1;j<p;++j) if(i*j%p==1) reciprocal[i]=j;
    }
    void undo(int mark){
        while(h>mark) lead[stack[--h]]=0;
    }
    bool add(Vec z,int rhs){
        int b=rhs;
        for(int i=0;i<a;++i) if(int v=z[i]){
            if(!lead[i]){
                int f=reciprocal[v];
                for(int k=i+1;k<a;++k) z[k]=z[k]*f%p;
                z[a]=b*f%p;
                lead[i]=1; stack[h++]=i; rows[i]=z;
                return true;
            }
            auto &w=rows[i];
            b=(b+(p-v)*w[a])%p;
            for(int k=i+1;k<a;++k) z[k]=(z[k]+(p-v)*w[k])%p;
        }
        return !b;
    }
};
#include "cache.hpp"
struct Search {
    const Frame &f;
    const U *text;
    int a,N,prev[64],stop[64];
    Basis basis;
    Cached cache;
    Vec delta[64]{},sum[64]{};
    int space=0,slot[64]{};
    Deck loc[65];
    uint64_t *stats;
    double end;
    Search(const Frame &f,int a,int N,uint64_t *stats,double end)
        : f(f),a(a),N(N),basis(a-1,f.mod),cache(a-1,f.mod),stats(stats),end(end) {}
    void prepare(const U *t){
        text=t; cache.reset();
        int last[30]; fill_n(last,a,-1);
        Vec count{};
        int start=0;
        for(int i=0;i<N;++i){
            int x=text[i];
            sum[i]=count;
            int k=prev[i]=last[x];
            if(k>=0) {
                for(int j=0;j<a-1;++j)
                    delta[i][j]=(count[j]+f.mod-sum[k][j])%f.mod;
            }
            last[x]=i;
            if(x==a-1) {
                stop[start]=i;
                start=i+1;
                count.fill(0);
            } else count[x]=(count[x]+1)%f.mod;
        }
        if(start<N) stop[start]=N;
    }
    bool visit(int l){
        if(((++stats[0])&65535)==0 && double(clock())/CLOCKS_PER_SEC>end) throw Deadline{};
        int last=stop[l];
        int bound=min(last+1,N);
        auto &pos=loc[l];
        for(int i=l;i<bound;i++){
            int k=prev[i];
            int y=slot[i]=pos[i];
            if(k<0) continue;
            int x=slot[k];
            if(f.origin[y]!=f.origin[x]){stats[1]++;return false;}
            if(f.len[y]==f.big) {
                int rhs=(f.at[y]-f.at[x]+f.big)%f.mod;
                if(!basis.add(delta[i],rhs)) {stats[2]++;return false;}
            }
        }
        if(bound==N) return true;
        int first=last;
        while(prev[first]>=0) first=prev[first];
        int u=space,v=slot[last];
        // At the first space no reader has yet been fixed. Later spaces
        // require the displacement that brings their observed card to it.
        bool fresh=first==last;
        int stride=fresh?1:f.len[v], low=fresh?0:(f.at[v]-f.at[u]+stride)%stride;
        int mark=basis.h;
        for(int d=low;d<f.order;d+=stride) {
            if(basis.add(sum[last],d%f.mod)) {
                if(fresh){
                    int y=v;
                    for(int i=0;i<d%f.len[v];i++) y=f.back[y];
                    space=y;
                }
                auto &next=loc[bound];
                for(int i=bound;i<N;i++) next[i]=f.move[d][pos[i]];
                if(visit(bound)) return true;
            } else stats[3]++;
            basis.undo(mark);
        }
        return false;
    }
    // Return the furthest consulted position of a failed subtree, or N on success.
    int fast(int l,uint64_t skipped){
        if(((++stats[0])&65535)==0 && double(clock())/CLOCKS_PER_SEC>end) throw Deadline{};
        int last=stop[l], bound=min(last+1,N);
        auto &pos=loc[l];
        for(int i=l;i<bound;i++){
            int k=prev[i];
            int y=slot[i]=pos[i];
            if(k<0) continue;
            int x=slot[k];
            if(f.origin[y]!=f.origin[x]){stats[1]++;return i;}
            if(f.len[y]==f.big) {
                int rhs=f.at[y]-f.at[x]+f.big;
                if(!cache.add(i,skipped,delta[i],rhs)) {stats[2]++;return i;}
            } else skipped|=uint64_t(1)<<i;
        }
        if(bound==N) return N;
        bool fresh=prev[last]<0;
        int v=slot[last],stride=fresh?1:f.len[v], low=fresh?0:(f.at[v]-f.at[space]+stride)%stride;
        int mark=cache.h,far=last;
        int group=lcm<int>(f.len[v],f.big);
        int diff=bound;
        while(diff<N && group%f.len[pos[diff]]==0) ++diff;
        for(int base=low;base<group;base+=stride){
            if(!cache.add(last+64,skipped,sum[last],base)) {stats[3]++;continue;}
            if(fresh){
                int y=v;
                for(int i=0;i<base%f.len[v];i++) y=f.back[y];
                space=y;
            }
            int root=cache.h;
            auto &next=loc[bound];
            for(int d=base;d<f.order;d+=group){
                for(int i=bound;i<N;i++) next[i]=f.move[d][pos[i]];
                int h=fast(bound,skipped);
                if(h==N) return N;
                far=max(far,h);
                cache.undo(root);
                if(h<diff) break;
            }
            cache.undo(mark);
        }
        return far;
    }

};
extern "C" int power_a(const U *b,const U *s,const U *q,int n,int a,const U *book,const int *starts,
                       int size,const U *wire,int N,U *out,uint64_t *stats,double left,int fast){
    Frame f(n,b,s,q);
    Search w(f,a,N,stats,double(clock())/CLOCKS_PER_SEC+left);
    for(int i=0;i<N;i++) w.loc[0][i]=f.start[wire[i]];
    try {
        for(int j=0;j<size;++j) {
            w.prepare(book+starts[j]);
            out[j]=fast?w.fast(0,0)==N:w.visit(0);
            w.cache.undo(0);
            w.basis.undo(0);
        }
    } catch (Deadline &) {return -1;}
    return f.mod;
}
