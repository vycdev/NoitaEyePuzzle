#include "only.cpp"
#include <vector>
#include <algorithm>
#include <numeric>
using namespace only;
using Mask=uint64_t;
struct Masks {
    vector<Mask> seq;
    Masks(const U *book,const int *starts,int size,int a,int N){
        for(int j=0;j<size;j++){
            Mask x=0;
            for(int t=0;t<N;t++) if(book[starts[j]+t]==a-1) x|=Mask(1)<<(63-t);
            seq.push_back(x);
        }
        sort(seq.begin(),seq.end());
        seq.erase(unique(seq.begin(),seq.end()),seq.end());
    }
};
struct Indexed {
    const vector<Mask> &seq;
    U back[83]{},dest[257][83]{};
    const U *w;
    int N,n,d,e;
    U *best;
    uint64_t nodes=0;
    double end;
    void search(int lo,int hi,int start,int reader,const Deck &pos){
        if(((++nodes)&65535)==0 && double(clock())/CLOCKS_PER_SEC>=end) throw Timeout{};
        Mask suffix=start==64?0:~Mask(0)>>start;
        Mask first=seq[lo]&suffix;
        int valid=first?__builtin_clzll(first):N;
        if(reader<0) fill_n(best,n,valid);
        else best[reader]=max<int>(best[reader],valid);
        while(lo<hi){
            Mask base=seq[lo],x=base&suffix;
            if(!x){++lo;continue;}
            int j=__builtin_clzll(x);
            Mask one=Mask(1)<<(63-j);
            int next=upper_bound(seq.begin()+lo,seq.begin()+hi,base|(one-1))-seq.begin();
            for(int k=0;k<=j-start;++k){
                int h=(j-start-k)*d+k*e;
                const U *p=dest[128+h];
                int r=p[pos[w[j]]];
                if(reader>=0 && reader!=r) continue;
                Deck child{};
                for(int u=0;u<n;u++) child[u]=back[p[pos[u]]];
                search(lo,next,j+1,r,child);
            }
            lo=next;
        }
    }
};
struct Direct:Test {
    using Test::Test;
    int base=0;
    void visit(int i,int slot,const Deck &deck){
        if(((++nodes)&65535)==0 && double(clock())/CLOCKS_PER_SEC>end) throw Timeout{};
        int j=i;
        while(j<N && text[0][j]!=a-1) ++j;
        if(slot<0) base=max(base,j); else out[slot]=max<int>(out[slot],j);
        if(j==N) return;
        for(int h=(j-i)*d;h<=(j-i)*e;h+=e-d){
            int r=slot;
            auto &p=g[128+h];
            if(r<0){
                r=0;
                while(deck[p[r]]!=wire[0][j]) ++r;
            } else if(deck[p[r]]!=wire[0][j]) continue;
            Deck child{};
            for(int t=0;t<n;t++) child[t]=deck[p[q[t]]];
            visit(j+1,r,child);
        }
    }
};
extern "C" Masks *masks(const U *book,const int *starts,int size,int a,int N){
    return new Masks(book,starts,size,a,N);
}
extern "C" void close_masks(Masks *p){delete p;}
extern "C" int frontier(Masks *ix,const U *book,const int *starts,int size,const U *wire,
                        const U *deck,const U *s,const U *q,int n,int a,int d,int e,int N,
                        int route,U *best,double left){
    try {
        if(route){
            Direct b(n,a,deck,s,q,d,e,N,left);
            b.out=best;
            b.wire[0]=wire;
            for(int k=0;k<size;k++){
                b.text[0]=book+starts[k];
                b.visit(0,-1,b.b);
            }
            for(int r=0;r<n;r++) best[r]=max<int>(best[r],b.base);
        } else {
            Indexed v{ix->seq,{}, {},wire,N,n,d,e,best,0,double(clock())/CLOCKS_PER_SEC+left};
            Deck pos{};
            for(int r=0;r<n;r++){
                v.back[q[r]]=r;
                v.dest[128][r]=r;
                pos[deck[r]]=r;
            }
            for(int h=1;h<=128;h++) for(int r=0;r<n;r++){
                v.dest[128+h][s[r]]=v.dest[127+h][r];
                v.dest[128-h][r]=s[v.dest[129-h][r]];
            }
            v.search(0,ix->seq.size(),0,-1,pos);
        }
        return ix->seq.size();
    } catch (Timeout &) {return -1;}
}
