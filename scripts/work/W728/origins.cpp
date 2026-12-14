// Forward cycle. Build Q from fresh positions with a rolling tape of draws.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
using namespace std;
using u32=uint32_t;
using u64=uint64_t;
using Deck=array<uint8_t,82>;
constexpr u32 P=2147483647;
#ifdef SPACING
#ifdef COINCIDENCE
#include "icc_forward.h"
#else
#include "spacing.h"
#endif
#endif
struct Cell {
#ifdef SPACING
    Space space;
#endif
    int tail[82]{},term[10]{},len=0;
    u32 forced[82][33]{}; // shared clock residues
    u32 agree[82][82]{};
    unsigned kw[82][2]{};
    u64 ans[2][2][11]{};
    void load(){
        string words[8];
        for(auto& k:words) cin>>k;
        for(int i=0;i<9;i++){
            int n,y; cin>>n;
#ifdef SPACING
            assert(n<=189);
            space.N[i]=n;
            space.total+=4*n/3;
#endif
            for(int t=0;t<n;t++){
                cin>>y;
#ifdef SPACING
                space.Y[i][t]=y;
#endif
                for(int p=1;p<=32;p++) forced[y][p]|=1u<<(t%p);
                for(int j=0;j<8;j++) kw[y][words[j][t%words[j].size()]-'0']|=1u<<j;
            }
            tail[y]=max(tail[y],n%3);
        }
        for(int x=0;x<82;x++){
            if(tail[x])term[len++]=x;
            for(int y=0;y<82;y++)for(int p=1;p<=32;p++)
                agree[x][y]+=!(forced[x][p]&forced[y][p]);
        }
#ifdef SPACING
        space.prepare();
#endif
        sort(term,term+len,[&](int a,int b){return tail[a]>tail[b];});
    }
    inline void check(int dir,const Deck& tocode,const Deck& toslot){
        // flags encode high/low still viable, with and without two trailing zero trits.
        unsigned f=3;
        for(int i=0;i<len;i++){
            int c=tocode[term[i]];
            if(c==81)continue;
            int two=tail[term[i]]==2;
            f&=((two?(c%9==0):(c%3==0)) | ((c<(two?9:27))<<1));
            if(!f)return;
        }
#ifdef SPACING
        for(int side=0;side<2;side++) if(f&(1u<<side))
            space.visit(dir,side,tocode,tail[toslot[81]]);
#else
        int a=toslot[0],b=toslot[81];
        int which=0xff&~(kw[a][1]|kw[b][0]);
        for(int side=0;side<2;side++) if(f&(1u<<side)){
            auto &o=ans[dir][side];
            for(int i=0;i<8;i++)o[i]+=(which>>i)&1;
            int step=tail[b]==2?9:tail[b]?3:1;
            int total=0;
            for(int i=0;i<81;i+=step)total+=agree[b][toslot[side?i/step:i]];
            o[8]+=total>0;
            o[9]+=total;
            o[10]++;
        }
#endif
    }
};
static Cell cells[4];
static u32 states[16384+81];
static inline u32 next_pm(u32 s){
    u64 m=u64(s)*16807;
    u32 x=(m&P)+(m>>31);
    return x>=P?x-P:x;
}
int main(){
    u32 state;
    u64 count;
    cin>>state>>count;
    for(auto &c:cells)c.load();
    assert(cin && state && state<P);
    Deck identity{};
    for(int i=0;i<82;i++)identity[i]=i;
    for(u64 block=0;block<count;block+=16384){
        if(clock()>1600.*CLOCKS_PER_SEC)return 3;
        int n=min<u64>(16384,count-block);
        for(int j=0;j<n+80;j++) states[j]=state=next_pm(state);
        state=states[n-1];
        for(int j=0;j<n;j++){
            Deck q=identity, inv;
            const u32* s=states+j;
            for(int i=81;i>=1;i--){
                u64 z=u64(*s++)*i+(P>>1);
                int a=(z+(z>>31)+1)>>31;
                swap(q[i],q[a]);
                inv[q[i]]=i;
            }
            inv[q[0]]=0;
            for(auto &c:cells) {
                c.check(0,inv,q);
                c.check(1,q,inv);
            }
        }
    }
#ifdef SPACING
    for(auto &c:cells)c.space.report();
#else
    for(auto &c:cells)for(auto &d:c.ans)for(auto &a:d){
        for(u64 x:a)cout<<x<<" ";
        cout<<"\n";
    }
#endif
    cerr<<double(clock())/CLOCKS_PER_SEC<<"\n";
}
