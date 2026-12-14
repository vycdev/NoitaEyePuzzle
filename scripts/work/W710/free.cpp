// Removing all later visits and distinctness. A fixed proposal and fallback
// per letter, including when both first occurrences skip.
#include <cstdint>
#include <vector>
#include <algorithm>
#include <array>
#include <cassert>
#include <numeric>
using namespace std;
using B=unsigned char;
using M=uint64_t;
constexpr int A=30;
using Row=array<B,A>;

struct Group {
    vector<M> bits;
    vector<int> blocks;
};
inline bool allow(int x,int y,int p,int q){return x==y || x==q || y==p;}
extern "C" int condition(int x,int y,int p,int q){return allow(x,y,p,q);}

extern "C" void first_only(const B *text,int n,const B *u,const B *v,int prev,
                           int k,int64_t *stats){
    int count=n-63, width=(count+63)/64;
    vector<Row> pos(count);
    array<int,A> freq{};
    array<int,A> order{};
    iota(order.begin(),order.end(),0);
    for(int i=0;i<count;i++){
        pos[i].fill(k);
        for(int t=0;t<k;t++){
            int c=text[i+t];
            if(pos[i][c]==k){pos[i][c]=t; ++freq[c];}
        }
    }
    sort(order.begin(),order.end(),[&](int a,int b){return freq[a]>freq[b];});
    sort(pos.begin(),pos.end(),[&](const Row& x,const Row& y){
        for(int c:order) if(x[c]!=y[c]) return x[c]<y[c];
        return false;
    });
    vector<Group> sets(A*k);
    for(int c:order) if(freq[c]){
        vector<vector<M>> where(k+1,vector<M>(width));
        for(int j=0;j<count;j++) where[pos[j][c]][j/64]|=M(1)<<(j%64);
        for(int t=0;t<k;t++){
            auto& g=sets[c*k+t];
            g.bits=where[k];
            for(int s=0;s<k;s++) if(allow(u[t],v[s],t?u[t-1]:prev,s?v[s-1]:prev))
                for(int m=0;m<width;m++) g.bits[m]|=where[s][m];
            for(int m=0;m<width;m++) if(g.bits[m]) g.blocks.push_back(m);
        }
    }
    // Offset multiplicities are retained on both sides.
    for(const Row& r:pos){
        Group* keep[A];
        int h=0;
        for(int c:order) if(r[c]<k) keep[h++]=&sets[c*k+r[c]];
        // Rows sorted by the most frequent letter cluster the first posting.
        for(int m:keep[0]->blocks){
            M block=keep[0]->bits[m];
            for(int j=1;j<h && block;j++) block&=keep[j]->bits[m];
            stats[0]+=__builtin_popcountll(block);
        }
        stats[1]+=keep[0]->blocks.size();
    }
}
